from fastapi import APIRouter
from app.services.loader import load_knowledge_base

router = APIRouter()

@router.post("/load-kb")
async def load_kb():
    count = await load_knowledge_base()
    return {
        "chunks_loaded": count,
        "message": "Knowledge base loaded successfully"
    }