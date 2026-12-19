
import sys
import time
import os
import logging
from main import Chunker
import chromadb
import hashlib
from fileParser import dirlist

logging.basicConfig(level=logging.INFO)

def get_collection():
    client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
    return client.get_or_create_collection(name=CHROMA_COLLECTION)

def hash_compare(list_of_files):
    hash_dict = {}
    for file in list_of_files:
        file_content = open(file, "r").read()
        file_hash = hashlib.md5(file_content.encode()).hexdigest()
        hash_dict[file] = file_hash
    return hash_dict

def rechunk(file) :
    chunks = Chunker(file).process()
    return chunks

def compare_chunks_with_db(chunks, file):
    results = get_collection().get(
        where={"filename": file},
        include=["documents", "metadatas"],
    )
    print(results)
    
if __name__ == "__main__":
    target_dir = os.getenv("TARGET_DIR", "/target")

    list_of_files = dirlist(target_dir)

    logging.info(f"Monitoring {len(list_of_files)} files in directory: {target_dir}")
    current_hash_dict = {}
    for file in list_of_files:
        file_content = open(file, "r").read()
        file_hash = hashlib.md5(file_content.encode()).hexdigest()
        current_hash_dict[file] = file_hash


    while (True):
        time.sleep(5)
        new_hash = hash_compare(list_of_files)
        for k, val in new_hash.items():
            if k not in current_hash_dict:
                current_hash_dict[k] = new_hash[k]
            elif current_hash_dict[k] != new_hash[k] :
                current_hash_dict[k] = new_hash[k]
                logging.info(f"file changed: {k}")
                new_chunks = rechunk(k)
                compare_chunks_with_db(new_chunks, k)


