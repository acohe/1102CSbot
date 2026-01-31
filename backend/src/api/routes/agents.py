"""Agent interaction API endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.src.knowledge.retrieval import rag_retriever

router = APIRouter()


class QueryRequest(BaseModel):
    """Query request model."""
    query: str
    top_k: int = 5
    category: str = None


class QueryResponse(BaseModel):
    """Query response model."""
    query: str
    results: list
    num_results: int


@router.post("/query", response_model=QueryResponse)
def query_knowledge_base(request: QueryRequest):
    """Query the knowledge base using RAG."""
    try:
        if request.category:
            results = rag_retriever.retrieve_by_category(
                query=request.query,
                category=request.category,
                top_k=request.top_k,
            )
        else:
            results = rag_retriever.retrieve(
                query=request.query,
                top_k=request.top_k,
            )

        return QueryResponse(
            query=request.query,
            results=results,
            num_results=len(results),
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str
    acquisition_id: int = None
    context: dict = None


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str
    sources: list = []


@router.post("/chat", response_model=ChatResponse)
def chat_with_agent(request: ChatRequest):
    """Chat with the AI agent."""
    # TODO: Implement full agent logic
    # For now, return a simple response
    return ChatResponse(
        response="Agent chat functionality coming soon!",
        sources=[],
    )
