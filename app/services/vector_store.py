from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from langchain_qdrant import QdrantVectorStore
from app.config import settings
from app.services.embeddings import get_embeddings

_client = None
_vector_store = None

async def init_vector_store():
    global _client, _vector_store
    _client = QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
        timeout=180 
    )
    collections = _client.get_collections()
    names = [c.name for c in collections.collections]
    if settings.collection_name not in names:
        _client.create_collection(
            collection_name=settings.collection_name,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE)
        )
    _vector_store = QdrantVectorStore(
        client=_client,
        collection_name=settings.collection_name,
        embedding=get_embeddings()
    )

def get_vector_store():
    return _vector_store