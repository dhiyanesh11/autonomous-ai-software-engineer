import time
import json
from .vector_store import VectorStore
from services.llm import LLMService
from tools.file_tools import safe_path


class MemoryManager:

    def __init__(self):
        self.store = VectorStore()

    def update_file_summary(self, relative_path: str, content: str = None):
        """
        Generates and stores/updates a concise summary of a file's contents in code_memory.
        """
        try:
            if content is None:
                file_path = safe_path(relative_path)
                if file_path.exists() and file_path.is_file():
                    content = file_path.read_text(encoding="utf-8")
                else:
                    return

            # Keep file contents summary generation concise
            prompt = (
                f"Generate a concise 2-line summary of the purpose and contents of the following file (path: {relative_path}):\n\n"
                f"{content[:2000]}"  # limit content size for LLM input
            )
            summary = LLMService.chat(
                system_prompt="You are an expert code summarizer. Be extremely brief.",
                user_prompt=prompt
            ).strip()

            metadata = {
                "path": relative_path,
                "type": "code",
                "updated_at": str(time.time()),
                "summary": summary
            }

            self.store.add_code_memory(f"file:{relative_path}", summary, metadata)
            print(f"  [Memory] Updated code summary for: {relative_path}")
        except Exception as e:
            print(f"  [Memory Warning] Failed to update file summary for {relative_path}: {e}")

    def delete_file_summary(self, relative_path: str):
        """
        Deletes a file's summary from code_memory when it is deleted.
        """
        try:
            self.store.delete_code_memory(f"file:{relative_path}")
            print(f"  [Memory] Deleted code summary for: {relative_path}")
        except Exception as e:
            print(f"  [Memory Warning] Failed to delete file summary for {relative_path}: {e}")

    def update_project_summary(self, user_message: str, plan_tasks: list):
        """
        Generates and stores/updates a project-level summary in project_memory based on plan execution.
        """
        try:
            tasks_str = json.dumps(plan_tasks, indent=2)
            prompt = (
                f"Based on the user request '{user_message}' and the executed task plan:\n"
                f"{tasks_str}\n\n"
                f"Generate a concise 2-3 line summary of the current project state, active features, database used, and authentication mechanisms."
            )
            summary = LLMService.chat(
                system_prompt="You are a senior system architect. Summarize the project state concisely.",
                user_prompt=prompt
            ).strip()

            metadata = {
                "type": "workspace",
                "updated_at": str(time.time()),
                "summary": summary
            }

            self.store.add_project_memory("project_summary", summary, metadata)
            print("  [Memory] Updated workspace/project summary.")
        except Exception as e:
            print(f"  [Memory Warning] Failed to update project summary: {e}")

    def extract_and_store_preferences(self, user_message: str):
        """
        Extracts long-term developer preferences from user messages and stores in conversation_memory.
        """
        try:
            prompt = (
                "Does the following user message contain any long-term developer preferences (e.g., framework preferences like Flask/Django, database preferences like Postgres/MySQL, tools like Docker, coding guidelines like PEP8, etc.)?\n"
                f"User Message: {user_message}\n\n"
                "If it contains preferences, extract them into a single-line string describing the preferences. "
                "If no preferences are found, reply ONLY with 'null'. Do NOT include any extra text or markdown."
            )
            pref = LLMService.chat(
                system_prompt="You are a developer preference analyzer.",
                user_prompt=prompt
            ).strip().lower()

            if "null" not in pref:
                pref_id = f"pref:{hash(user_message)}"
                metadata = {
                    "type": "preference",
                    "updated_at": str(time.time()),
                    "summary": pref
                }
                self.store.add_conversation_memory(pref_id, pref, metadata)
                print(f"  [Memory] Stored developer preference: {pref}")
        except Exception as e:
            print(f"  [Memory Warning] Failed to extract developer preference: {e}")

    def search(self, query: str, top_k: int = 5) -> str:
        """
        Performs a RAG search across collections and formats results as context.
        """
        try:
            code_mems = self.store.search_code_memory(query, top_k=top_k)
            proj_mems = self.store.search_project_memory(query, top_k=top_k)
            conv_mems = self.store.search_conversation_memory(query, top_k=top_k)

            all_mems = code_mems + proj_mems + conv_mems
            # Sort by distance (smaller distance = more relevant)
            all_mems.sort(key=lambda x: x.get("distance", 1.0))

            selected = all_mems[:top_k]
            if not selected:
                return ""

            context = "\n=== RELEVANT PROJECT CONTEXT FROM MEMORY ===\n"
            for mem in selected:
                path_prefix = ""
                if mem["type"] == "code" and "path" in mem["metadata"]:
                    path_prefix = f" (Path: {mem['metadata']['path']})"
                context += f"[{mem['type'].upper()} MEMORY]{path_prefix} {mem['document']}\n"
            context += "============================================\n"
            return context
        except Exception as e:
            print(f"  [Memory Warning] Failed to query vector memory: {e}")
            return ""

    def clear_all_memories(self):
        """
        Clear all database collections.
        """
        self.store.clear_all()
