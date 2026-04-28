# from langchain_community.document_loaders import DirectoryLoader, UnstructuredMarkdownLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from app.services.vector_store import get_vector_store
# import os

# DOCS_PATH = os.path.join(os.path.dirname(__file__), "docs")

# async def load_knowledge_base():
#     """Load and embed all docs into Qdrant. Run once on setup."""
#     loader = DirectoryLoader(
#         DOCS_PATH,
#         glob="**/*.md",
#         loader_cls=UnstructuredMarkdownLoader
#     )
#     docs = loader.load()
    
#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=500,
#         chunk_overlap=50,
#         separators=["\n\n", "\n", ".", " "]
#     )
#     chunks = splitter.split_documents(docs)
    
#     vs = get_vector_store()
#     await vs.aadd_documents(chunks)
#     return len(chunks)
from langchain_community.document_loaders import DirectoryLoader, PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.services.vector_store import get_vector_store
import os
import asyncio
DOCS_PATH = os.path.join(os.path.dirname(__file__), "../knowledge_base/docs")

async def load_knowledge_base():
    loader = DirectoryLoader(
        DOCS_PATH,
        glob="**/*.pdf",
        loader_cls=PyMuPDFLoader
    )
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100
    )
    chunks = splitter.split_documents(docs)

    vs = get_vector_store() 

    batch_size = 20
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i+batch_size]
        await vs.aadd_documents(batch)
        try:
            await vs.aadd_documents(batch)
            print(f"Uploaded batch {i//batch_size + 1}")
        except Exception as e:
            print(f"Batch failed: {e}")

        await asyncio.sleep(1)
        print(f"Uploaded batch {i//batch_size + 1}")


    return len(chunks)