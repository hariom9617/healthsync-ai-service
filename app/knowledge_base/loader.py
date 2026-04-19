from langchain_community.document_loaders import DirectoryLoader, UnstructuredMarkdownLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.services.vector_store import get_vector_store
import os

DOCS_PATH = os.path.join(os.path.dirname(__file__), "docs")

async def load_knowledge_base():
    """Load and embed all docs into Qdrant. Run once on setup."""
    loader = DirectoryLoader(
        DOCS_PATH,
        glob="**/*.md",
        loader_cls=UnstructuredMarkdownLoader
    )
    docs = loader.load()
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", " "]
    )
    chunks = splitter.split_documents(docs)
    
    vs = get_vector_store()
    await vs.aadd_documents(chunks)
    return len(chunks)
