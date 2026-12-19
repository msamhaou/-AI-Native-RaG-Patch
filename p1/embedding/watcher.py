from watchdog.observers.polling import PollingObserver
from watchdog.events import FileSystemEventHandler, FileModifiedEvent
import logging
import time
import os
import sys
import threading
import signal
import hashlib
from main import Chunker
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    stream=sys.stdout,  # so `docker logs` shows it
)

MODEL_NAME = os.getenv(
        "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )
model = SentenceTransformer(MODEL_NAME)


def get_collection():
    CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
    CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
    CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "codebase")
    client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
    return client.get_or_create_collection(name=CHROMA_COLLECTION)

def _rechunk(file):
    filename = os.path.basename(file)
    if not filename.endswith(".py"):
        logging.info(f"Skipping non-Python file: {file}")
        return

    collection = get_collection()          # create once, reuse
    existing = collection.get(where={"file": filename}, include=["metadatas"])
    existing_hashes = {i: m["hash"] for i, m in zip(existing["ids"], existing["metadatas"])}

    try:
        chunks = Chunker(file).process()
    except Exception as e:
        logging.error(f"Error processing file: {file}, Error: {e}")
        return

    lines = Path(file).read_text().splitlines()   # read once
    prefix = filename.removesuffix(".py")
    current_ids = set()

    for chunk in chunks:
        key, val = next(iter(chunk.items()))
        id = f"{prefix}::{key}"
        current_ids.add(id)

        text = "\n".join(lines[val["startLine"] - 1:val["endLine"]])
        h = hashlib.sha256(text.encode()).hexdigest()
        meta = {"file": filename, "startLine": val["startLine"],
                "endLine": val["endLine"], "hash": h}

        if id not in existing_hashes:
            logging.info(f"New chunk detected: {id}. Storing in database.")
        elif existing_hashes[id] != h:
            logging.info(f"Chunk {id} has changed. Updating in database.")
        else:
            continue  # unchanged

        collection.upsert(
            ids=[id],
            embeddings=[model.encode(text).tolist()],
            metadatas=[meta],
            documents=[text],
        )

    stale = [i for i in existing_hashes if i not in current_ids]
    if stale:
        collection.delete(ids=stale)
        for i in stale:
            logging.info(f"Chunk {i} no longer exists. Removing from database.")

class FileChangeHandler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback

    def on_modified(self, event: FileModifiedEvent):
        if isinstance(event, FileModifiedEvent):
            logging.info(f"File modified: {event.src_path}")
            self.callback(event.src_path)

def main():
    target = os.getenv("TARGET_DIR", "/target")
    if not os.path.isdir(target):
        logging.error(f"TARGET_DIR does not exist: {target}")
        sys.exit(1)

    observer = PollingObserver(timeout=2)
    observer.schedule(
        FileChangeHandler(callback=lambda path: _rechunk(path)),
        path=target,
        recursive=True,
    )
    observer.start()
    logging.info(f"Watching {target}")

    # Wait until Ctrl+C or `docker stop` (SIGTERM)
    stop = threading.Event()
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    signal.signal(signal.SIGTERM, lambda *_: stop.set())

    try:
        while not stop.is_set() and observer.is_alive():
            stop.wait(1)  # sleeps, wakes immediately on signal
    finally:
        logging.info("Stopping watcher...")
        observer.stop()
        observer.join()

if __name__ == "__main__":
    main()
