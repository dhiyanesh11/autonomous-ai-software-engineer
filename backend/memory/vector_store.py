import chromadb
from pathlib import Path
from .embedder import Embedder

DB_PATH = Path(__file__).resolve().parent.parent.parent / "vector_db" / "chroma"


class VectorStore:

    def __init__(self):
        DB_PATH.mkdir(parents=True, exist_ok=True)
        # Initialize persistent client
        self.client = chromadb.PersistentClient(path=str(DB_PATH))
        self.ef = Embedder.get_embedding_function()

        # Collections
        self.code_collection = self.client.get_or_create_collection(
            "code_memory", embedding_function=self.ef
        )
        self.project_collection = self.client.get_or_create_collection(
            "project_memory", embedding_function=self.ef
        )
        self.conversation_collection = self.client.get_or_create_collection(
            "conversation_memory", embedding_function=self.ef
        )

    def add_code_memory(self, doc_id: str, document: str, metadata: dict):
        self.code_collection.upsert(ids=[doc_id], documents=[document], metadatas=[metadata])

    def add_project_memory(self, doc_id: str, document: str, metadata: dict):
        self.project_collection.upsert(ids=[doc_id], documents=[document], metadatas=[metadata])

    def add_conversation_memory(self, doc_id: str, document: str, metadata: dict):
        self.conversation_collection.upsert(ids=[doc_id], documents=[document], metadatas=[metadata])

    def search_code_memory(self, query: str, top_k: int = 5) -> list[dict]:
        res = self.code_collection.query(query_texts=[query], n_results=top_k)
        return self._format_results(res, "code")

    def search_project_memory(self, query: str, top_k: int = 5) -> list[dict]:
        res = self.project_collection.query(query_texts=[query], n_results=top_k)
        return self._format_results(res, "project")

    def search_conversation_memory(self, query: str, top_k: int = 5) -> list[dict]:
        res = self.conversation_collection.query(query_texts=[query], n_results=top_k)
        return self._format_results(res, "conversation")

    def delete_code_memory(self, doc_id: str):
        try:
            self.code_collection.delete(ids=[doc_id])
        except Exception:
            pass

    def delete_project_memory(self, doc_id: str):
        try:
            self.project_collection.delete(ids=[doc_id])
        except Exception:
            pass

    def delete_conversation_memory(self, doc_id: str):
        try:
            self.conversation_collection.delete(ids=[doc_id])
        except Exception:
            pass

    def clear_all(self):
        for coll in [self.code_collection, self.project_collection, self.conversation_collection]:
            try:
                res = coll.get()
                if res and res.get("ids"):
                    coll.delete(ids=res["ids"])
            except Exception as e:
                print(f"Error clearing collection: {e}")

    def _format_results(self, raw_results, mem_type) -> list[dict]:
        formatted = []
        if not raw_results or not raw_results.get("documents") or len(raw_results["documents"]) == 0:
            return formatted

        docs = raw_results["documents"][0]
        ids = raw_results["ids"][0]
        metadatas = (
            raw_results["metadatas"][0]
            if raw_results.get("metadatas")
            else [None] * len(docs)
        )
        distances = (
            raw_results["distances"][0]
            if raw_results.get("distances")
            else [0.0] * len(docs)
        )

        for d, i, m, dist in zip(docs, ids, metadatas, distances):
            formatted.append({
                "id": i,
                "document": d,
                "metadata": m or {},
                "distance": dist,
                "type": mem_type
            })
        return formatted
