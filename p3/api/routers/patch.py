from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Literal
from config import llm_coder, OLLAMA_CODER_MODEL, client, CHROMA_COLLECTION, embedding_model, STEmbedding
from validators.validators import PatchQuery, QueryRequest
from services.retriever import retrieve_service
import logging
from prompts.patcher.prompts import PATCH_USER_PROMPT, PATCH_SYSTEM_PROMPT

router = APIRouter()

class FileChange(BaseModel):
    path: str
    op: Literal["create", "modify", "delete"]
    content: str

class Patch(BaseModel):
    summary: str
    files: list[FileChange]

logging.basicConfig(level=logging.INFO)
@router.post("/patch")
async def patch_service(patch_query: PatchQuery):
    query = patch_query.query
    top_k = patch_query.top_k
    max_attempts = patch_query.max_attempts

    results = await retrieve_service(QueryRequest(query=query, top_k=top_k))

    if not results:
        raise HTTPException(
            status_code=404,
            detail="No relevant documents found for the given query.",
        )

    collection = client.get_collection(name=CHROMA_COLLECTION)
    for p in results["results"]:
        logging.info(p["metadata"]["file"])
    #collection.get(include=["documents", "metadatas"],where={file_name: {"$in": [item["metadata"]["file"] for item in results["results"]]}})
    context = "\n".join([f"Document: {item['document']}\nMetadata: {item['metadata']}\nScore: {item['score']}" for item in results["results"]])
    user_prompt = PATCH_USER_PROMPT.format(query=query, context=context)
   

    
    llm_response = await llm_coder.chat(
        model=OLLAMA_CODER_MODEL,
        messages=[
            {"role": "user", "content": user_prompt},
            {"role": "system", "content": PATCH_SYSTEM_PROMPT}
        ],
        format=Patch.model_json_schema(),
        options={"temperature": 0.1}
    )

    llm_content = llm_response["message"]["content"]
    logging.info(f"LLM_CODER Response: {llm_content}")
    try:
        patch = Patch.model_validate_json(llm_content)
    except Exception as e:
        logging.error(f"Error parsing LLM response: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error parsing LLM response: {e}",
        )
    
    return {"patch":patch, "results":results}
