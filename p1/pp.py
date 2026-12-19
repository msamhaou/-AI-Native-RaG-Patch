import hashlib
import os
from pathlib import Path
import ast
import pprint
from sentence_transformers import SentenceTransformer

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
        return self.chunks

# def rechunk(chunks):
#     for chunk in chunks:
#         key, val = next(iter(chunk.items()))
#         if  "childs" in val and val["childs"]:
#             print(val)

def store_chunk_db(chunks, collection, lines, file_name):
    list_of_ids = []
    list_of_embeds = []
    list_of_metadata = []

    MODEL_NAME = os.getenv(
        "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )
    model = sentenceTransformer(MODEL_NAME)

    for i, chunk in enumerate(chunks) :
        key, val = next(iter(chunk.items()))
        s = val["startLine"]
        e = val["endLine"]
        chunk_line = '\n'.join(lines[s-1:e])
        hash = hashlib.sha256(chunk_line.encode()).hexdigest()

        #best practice is to store list of ids,
        #store list of docs
        #then store list of embeddings
        list_of_ids.append(f"{file_name.removesuffix('.py')}::{key}")
        list_of_embeds.append(model.encode(chunk_line).tolist())
        list_of_metadata.append({"file": file_name, "startLine": s, "endLine": e, "hash": hash})

    collection.upsert(
        ids=list_of_ids,
        embeddings=list_of_embeds,
        metadata=list_of_metadata
    )
    pass
    
if __name__ == "__main__":

    file_path = "../target.py"
    file = Path(file_path)
    lines = file.read_text().splitlines()
    chunker = Chunker(file_path)
    chunks = chunker.process()

    store_chunk_db(chunks, collection=None, lines=lines, file_name=file.name)
    