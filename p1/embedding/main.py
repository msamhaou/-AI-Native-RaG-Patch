import hashlib
import os
from pathlib import Path
import ast
import pprint
from sentence_transformers import SentenceTransformer
import chromadb
from fileParser import dirlist
import logging

# logging.basicConfig(level=logging.INFO)

def _chunker(node):
    res = {
        node.name :{

            "startLine" : node.lineno,
            "endLine" : node.end_lineno,
            "childs": []
        }
    }

    stack = [(node, res[node.name]["childs"])]

    while (stack):
        parent, children = stack.pop()
        nest = []
        for child in parent.body:
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                childInfo = {
                    child.name :{
                        "startLine" : child.lineno,
                        "endLine" : child.end_lineno,
                        "childs" : []
                    }
                }
                children.append(childInfo)
                nest.append((child, childInfo[child.name]["childs"]))
        stack.extend(nest)
    
    return res

class Chunker:
    def __init__(self, file_path):
        self.file_path = file_path
        self.tree = ast.parse(source=Path(file_path).read_text())
        self.chunks = []
        self.startLine = 0
        self.endLine = 0
        self.body_count = 0
        self.flag = False
        self.body_info = []

    def process(self):
        for node in ast.iter_child_nodes(self.tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                if self.flag:
                    self.chunks.extend(self.body_info)
                    self.body_info.clear()
                    self.body_count += 1
                    self.flag = False
                self.chunks.append(_chunker(node))
            else:
                if not self.flag :
                    self.body_info.append(
                        {
                            "body_" + str(self.body_count): {
                                "startLine" : node.lineno,
                                "endLine": node.end_lineno
                            }
                        }
                    )
                    self.flag = True
                else :
                    self.body_info[-1]["body_"+str(self.body_count)]["endLine"] = node.end_lineno
        if self.flag:
            self.chunks.extend(self.body_info)
            self.body_info.clear()
            self.body_count += 1
            self.flag = False
        return self.chunks

# def rechunk(chunks):
#     for chunk in chunks:
#         key, val = next(iter(chunk.items()))
#         if  "childs" in val and val["childs"]:
#             print(val)

def store_chunk_db(chunks, collection, lines, file_name):
    if not chunks:
        return

    list_of_ids = []
    list_of_embeds = []
    list_of_metadata = []
    list_of_documents = []

    MODEL_NAME = os.getenv(
        "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )
    model = SentenceTransformer(MODEL_NAME)

    for i, chunk in enumerate(chunks) :
        key, val = next(iter(chunk.items()))
        s = val["startLine"]
        e = val["endLine"]
        chunk_line = '\n'.join(lines[s-1:e])
        hash = hashlib.sha256(chunk_line.encode()).hexdigest()

        list_of_ids.append(f"{file_name.removesuffix('.py')}::{key}")
        list_of_embeds.append(model.encode(chunk_line).tolist())
        list_of_metadata.append({"file": file_name, "startLine": s, "endLine": e, "hash": hash})
        list_of_documents.append(chunk_line)

    collection.upsert(
        ids=list_of_ids,
        embeddings=list_of_embeds,
        metadatas=list_of_metadata,
        documents=list_of_documents,
    )
    pass

    
if __name__ == "__main__":
    target_dir = Path(os.getenv("TARGET_DIR", "/target"))
    # logging.info(f"Target directory: {target_dir}")
    chroma_client = chromadb.HttpClient(
        host=os.getenv("CHROMA_HOST", "chromadb"),
        port=int(os.getenv("CHROMA_PORT", "8000")),
    )
    chroma_client.delete_collection(name=os.getenv("CHROMA_COLLECTION", "codebase"))
    collection = chroma_client.get_or_create_collection(
        name=os.getenv("CHROMA_COLLECTION", "codebase")
    )

    dirl = dirlist(str(target_dir))

    for files in dirl:
        file_path = Path(files)
        if file_path.suffix != ".py":
            continue
        lines = file_path.read_text().splitlines()
        chunker = Chunker(files)
        chunks = chunker.process()

        file_name = file_path.relative_to(target_dir).as_posix()
        store_chunk_db(
            chunks,
            collection=collection,
            lines=lines,
            file_name=file_name,
        )



