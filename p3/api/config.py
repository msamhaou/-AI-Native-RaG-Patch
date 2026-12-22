import os
import chromadb
from sentence_transformers import SentenceTransformer
import ollama

TARGET_DIR = os.getenv("TARGET_DIR", "/workspace")
TARGET_DIR_HOST = os.getenv("TARGET_DIR_HOST", "unknown")
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
)
CHROMA_HOST = os.getenv("CHROMA_HOST", "chromadb")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
CHROMA_COLLECTION = os.getenv("CHROMA_COLLECTION", "codebase")
MODEL_NAME = os.getenv(
        "EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2"
    )
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

OLLAMA_CODER_HOST = os.getenv("OLLAMA_CODER_HOST", "http://ollama-coder:11434")
OLLAMA_CODER_MODEL = os.getenv("OLLAMA_CODER_MODEL", "qwen2.5-coder:3b")

embedding_model = SentenceTransformer(MODEL_NAME)
client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)


from chromadb import Documents, EmbeddingFunction, Embeddings

class STEmbedding(EmbeddingFunction):
    def __init__(self, model):
        self.model = model

    def __call__(self, input: Documents) -> Embeddings:
        return self.model.encode(list(input)).tolist()

    @staticmethod
    def name() -> str:
        return "sentence-transformer-local"

    def get_config(self):
        return {}

    @staticmethod
    def build_from_config(config):
        raise NotImplementedError("Rebuild with the model instance")



llm = ollama.AsyncClient(host=OLLAMA_HOST)

llm_coder = ollama.AsyncClient(host=OLLAMA_CODER_HOST)
