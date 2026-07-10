from pathlib import Path
from .base import BaseTool

from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = BACKEND_ROOT / "workspace"


def safe_path(relative_path: str):
    target = (WORKSPACE / relative_path).resolve()

    if WORKSPACE not in target.parents and target != WORKSPACE:
        raise ValueError("Access denied.")

    return target


class ReadFileTool(BaseTool):

    name = "read_file"

    description = "Read the contents of a file from the workspace."

    parameters = {
        "path": {
            "type": "string",
            "description": "Relative path of the file."
        }
    }

    def execute(self, path):

        try:
            file = safe_path(path)

            return {
                "success": True,
                "content": file.read_text(encoding="utf-8")
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class WriteFileTool(BaseTool):

    name = "write_file"

    description = "Create or overwrite a file inside the workspace."

    parameters = {
        "path": {
            "type": "string",
            "description": "Relative file path."
        },
        "content": {
            "type": "string",
            "description": "Content to write."
        }
    }

    def execute(self, path, content):

        try:
            file = safe_path(path)

            file.parent.mkdir(parents=True, exist_ok=True)

            file.write_text(content, encoding="utf-8")

            return {
                "success": True
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class DeleteFileTool(BaseTool):

    name = "delete_file"

    description = "Delete a file from the workspace."

    parameters = {
        "path": {
            "type": "string",
            "description": "Relative file path."
        }
    }

    def execute(self, path):

        try:
            file = safe_path(path)

            file.unlink()

            return {
                "success": True
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


class ListFilesTool(BaseTool):

    name = "list_files"

    description = "List files inside a workspace directory."

    parameters = {
        "path": {
            "type": "string",
            "description": "Directory path.",
            "default": ""
        }
    }

    def execute(self, path=""):

        try:

            folder = safe_path(path)

            files = []

            for item in folder.iterdir():
                files.append(item.name)

            return {
                "success": True,
                "files": files
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }