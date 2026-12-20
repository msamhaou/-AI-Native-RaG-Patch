
from fastapi import APIRouter, HTTPException
from config import *
from pydantic import BaseModel, validator
from config import client, CHROMA_COLLECTION, embedding_model, STEmbedding, llm, OLLAMA_MODEL
import bm25s
from fastapi.responses import StreamingResponse
import logging

class QueryRequest(BaseModel):
    query: str
    top_k: int = 5

    @validator("query")
    def query_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Query must not be empty")
        return v

    @validator("query")
    def query_must_not_be_too_long(cls, v):
        if len(v) > 500:
            raise ValueError("Query must not exceed 500 characters")
        return v
    


router = APIRouter()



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


@router.post("/retriever")
async def retrieve(query_request: QueryRequest):
    return await retrieve_service(query_request)



# async def llm_service(query, retrieved_data):
#     try:
#         stream = await llm.chat(model=OLLAMA_MODEL, messages=[
#                 {"role": "user", "content": f"Based on the following information, answer the question: {query_request.query}"},
#                 {"role": "system", "content": f"Here are the relevant documents: {res}"}
#             ])
#     except Exception as e:
#         print(f"Error occurred while calling LLM: {e}")
#         return None

#     return llm
    
@router.post("/retriever/ask",response_class=StreamingResponse)
async def ask(query_request: QueryRequest):
    res = await retrieve_service(query_request)

    context = "\n".join([f"Document: {item['document']}\nMetadata: {item['metadata']}\nScore: {item['score']}" for item in res["results"]])
    logging.info(f"Context for LLM: {context}")
    llm_response = await llm.chat(model=OLLAMA_MODEL, messages=[
        {"role": "user", "content": f"Based on the following information, answer the question: {query_request.query}"},
        {"role": "system", "content": f"Here are the relevant documents: {context}"},
    ],
    stream=True
    )
    async for msg in llm_response:
        yield msg["message"]["content"]
    
