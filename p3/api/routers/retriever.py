
from fastapi import APIRouter
from config import *
from config import llm, OLLAMA_MODEL
from fastapi.responses import StreamingResponse
import logging
from validators.validators import QueryRequest
from services.retriever import retrieve_service
    


router = APIRouter()


@router.post("/retriever")
async def retrieve(query_request: QueryRequest):
    return await retrieve_service(query_request)

    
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
    
