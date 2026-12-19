from sentence_transformers import SentenceTransformer
from fileParser import fileParse, dirlist
import os

MODEL_NAME = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)
model = SentenceTransformer(MODEL_NAME)

def embed_file(file_path:str):
    chunks = fileParse(file_path)
    embeddings = model.encode(chunks)
    return embeddings

def embed_dir(targetDir:str):
    list_files = dirlist(targetDir)
    embeddings_dict = {}
    for i, file in enumerate(list_files):
        if file.endswith('.py'):
            embed_f = embed_file(file)
            for j, chunk in enumerate(embed_f):
                embeddings_dict[f"{file}_chunk_{j}"] = {
                    "file": file,
                    "embed": chunk,
                    "chunk": j
                }
    return embeddings_dict
