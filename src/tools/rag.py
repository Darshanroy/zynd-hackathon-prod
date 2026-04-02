import os
from langchain_community.vectorstores import Chroma, FAISS
from langchain_core.documents import Document

from functools import lru_cache

@lru_cache(maxsize=1)
def get_retriever():
    # Helper to get absolute path to chroma_db from src/
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    chroma_path = os.path.join(base_dir, "chroma_db")
    faiss_path = os.path.join(base_dir, "faiss_db")
    
    from langchain_huggingface import HuggingFaceEmbeddings
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-mpnet-base-v2")
    
    # 1. Try ChromaDB
    if os.path.exists(chroma_path):
        try:
            vector_store = Chroma(
                persist_directory=chroma_path,
                embedding_function=embeddings
            )
            return vector_store.as_retriever(search_kwargs={"k": 3})
        except Exception as e:
            print(f"Error loading ChromaDB: {e}")
            
    # 2. Try FAISS Fallback
    if os.path.exists(faiss_path):
        try:
            vector_store = FAISS.load_local(
                faiss_path, 
                embeddings, 
                allow_dangerous_deserialization=True
            )
            return vector_store.as_retriever(search_kwargs={"k": 3})
        except Exception as e:
            print(f"Error loading FAISS: {e}")

    # 3. Ultimate Fallback (Mock)
    print("Warning: No valid vector database found. Using Mock Retriever.")
    return _mock_retriever

class MockRetriever:
    def invoke(self, query):
        return [Document(page_content="Mock policy content regarding " + query)]

_mock_retriever = MockRetriever()
