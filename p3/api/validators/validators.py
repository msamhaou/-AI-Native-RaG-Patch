from pydantic import BaseModel, validator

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


class PatchQuery(QueryRequest):
    max_attempts: int = 3