import json
from pathlib import Path
from datetime import datetime

HISTORY_FILE = Path(__file__).resolve().parent.parent / "history.json"


class HistoryManager:

    @staticmethod
    def get_all() -> list:
        if not HISTORY_FILE.exists():
            return []
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            return []

    @staticmethod
    def add_record(record: dict):
        records = HistoryManager.get_all()
        # Add metadata
        record["id"] = len(records) + 1
        record["timestamp"] = datetime.now().isoformat()
        records.insert(0, record)  # Newest first
        try:
            HISTORY_FILE.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception as e:
            print(f"[HistoryManager Error] Failed to write history: {e}")
