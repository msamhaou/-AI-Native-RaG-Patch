
from fastapi import HTTPException
from config import *
from config import client, CHROMA_COLLECTION, embedding_model, STEmbedding, llm, OLLAMA_MODEL
import bm25s
from fastapi.responses import StreamingResponse
import logging

from validators.validators import QueryRequest

async def retrieve_service(query_request: QueryRequest):
    collection = client.get_or_create_collection(name=CHROMA_COLLECTION, embedding_function=STEmbedding(embedding_model),configuration={"hnsw": {"space": "cosine"}},)
    query = query_request.query
    top_k = query_request.top_k

    results = collection.query(
        query_texts=[query],
        n_results=30,
        include=["documents", "metadatas"],
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    _, reranked_scores = rerank_results(documents, query, len(documents))

    id_scores = {i:score for i, score in enumerate(reranked_scores[0])}

    sorted_id_by_score = {k: v for k, v in sorted(id_scores.items(), key=lambda item: item[1], reverse=True)}
    documents_res = [documents[i] for i in sorted_id_by_score.keys()]
    metadatas_res = [metadatas[i] for i in sorted_id_by_score.keys()]
    scores_res = [reranked_scores[0][i].item() for i in sorted_id_by_score.keys()]

    if not documents:
        raise HTTPException(
            status_code=404,
            detail="No relevant documents found for the given query.",
        )

    return {
        "results": [
            {"document": doc, "metadata": meta, "score": score}
            for doc, meta, score in zip(documents_res, metadatas_res, scores_res)
        ][:top_k]
    }

def rerank_results(results, query, k):
    retriever = bm25s.BM25(corpus=results)
    retriever.index(bm25s.tokenize(results))
    res,scores = retriever.retrieve(bm25s.tokenize(query), k=k)
    return res, scores
