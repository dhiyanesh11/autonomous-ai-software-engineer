from memory.memory_manager import MemoryManager


class MemoryAgent:
    _manager = MemoryManager()

    @staticmethod
    def retrieve_context(query: str, top_k: int = 5) -> str:
        """
        Queries the vector memory collections for context top-k relevant records.
        """
        return MemoryAgent._manager.search(query, top_k=top_k)

    @staticmethod
    def extract_preferences(query: str):
        """
        Filters and logs long-term developer preferences.
        """
        MemoryAgent._manager.extract_and_store_preferences(query)

    @staticmethod
    def update_summary(query: str, tasks: list):
        """
        Regenerates and stores the updated project summary.
        """
        MemoryAgent._manager.update_project_summary(query, tasks)

    @staticmethod
    def update_file_summary(file_path: str):
        """
        Regenerates and stores file summary.
        """
        MemoryAgent._manager.update_file_summary(file_path)
