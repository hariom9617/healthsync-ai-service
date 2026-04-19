from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse
from app.services.rag_service import get_rag_response
from app.models.schemas import ChatRequest, ChatResponse
import json

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Non-streaming chat endpoint."""
    reply = await get_rag_response(
        message=req.message,
        user_context=req.user_context,
        conversation_history=req.conversation_history,
        stream=False
    )
    return ChatResponse(reply=reply, model="llama-3.1-8b-instant")

@router.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    """SSE streaming chat endpoint."""
    async def generate():
        stream = await get_rag_response(
            message=req.message,
            user_context=req.user_context,
            conversation_history=req.conversation_history,
            stream=True
        )
        async for chunk in stream:
            delta = chunk.content
            if delta:
                yield {"data": json.dumps({"delta": delta})}
        yield {"data": json.dumps({"done": True})}
    
    return EventSourceResponse(generate())
