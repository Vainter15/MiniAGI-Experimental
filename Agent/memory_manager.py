from langchain_core.documents import Document
from datetime import datetime

class MemoryManager:
    def __init__(self, vector_store):
        self.store = vector_store

    def add_insight(self, text: str):
        self.store.add_documents([Document(page_content=text, metadata={"time": datetime.now().isoformat()})])

    def get_relevant_context(self, query: str, k=2) -> str:
        try:
            docs = self.store.similarity_search(query, k=k)
            return "\n".join([f"- {d.page_content}" for d in docs]) if docs else ""
        except: return ""