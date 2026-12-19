import os

import chromadb
from fastapi import FastAPI, HTTPException

TARGET_DIR = os.getenv("TARGET_DIR", "/workspace")
TARGET_DIR_HOST = os.getenv("TARGET_DIR_HOST", "unknown")
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)
CHROMA_HOST = os.getenv("CHROMA_HOST", "chromadb")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "codebase")

app = FastAPI(title="Embedding Index API")


def get_collection():
    client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)
    return client.get_or_create_collection(name=CHROMA_COLLECTION)


def get_index_status() -> dict[str, str | int]:
    collection = get_collection()
    return {
        "target_dir": TARGET_DIR,
        "target_dir_host": TARGET_DIR_HOST,
        "embedding_model": EMBEDDING_MODEL,
        "vector_database": f"ChromaDB ({CHROMA_HOST}:{CHROMA_PORT})",
        "collection": CHROMA_COLLECTION,
        "indexed_chunks": collection.count(),
    }


@app.get("/status")
def status() -> dict[str, str | int]:
    return get_index_status()


@app.get("/files")
def files() -> dict[str, list[dict[str, object]]]:
    records = get_collection().get(include=["documents", "metadatas"])
    documents = records["documents"]
    metadatas = records["metadatas"]
    if documents is None or metadatas is None:
        raise HTTPException(
            status_code=503,
            detail="Indexed chunks are missing source documents; reindex the files.",
        )

    chunks_by_file: dict[str, list[dict[str, object]]] = {}
    for document, metadata in zip(documents, metadatas, strict=True):
        if document is None or metadata is None:
            raise HTTPException(
                status_code=503,
                detail="Indexed chunks are missing source documents; reindex the files.",
            )
        file_name = metadata.get("file")
        start_line = metadata.get("startLine")
        end_line = metadata.get("endLine")
        if (
            not isinstance(file_name, str)
            or not isinstance(start_line, int)
            or not isinstance(end_line, int)
        ):
            raise HTTPException(
                status_code=503,
                detail="Indexed chunks are missing file or line metadata; reindex the files.",
            )
        chunks_by_file.setdefault(file_name, []).append(
            {
                "content": document,
                "start_line": start_line,
                "end_line": end_line,
            }
        )

    return {
        "files": [
            {
                "file": file_name,
                "chunks": sorted(
                    chunks,
                    key=lambda chunk: chunk["start_line"],
                ),
            }
            for file_name, chunks in sorted(chunks_by_file.items())
        ]
    }
