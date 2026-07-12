import sys
from pathlib import Path
import os
import shutil

# Ensure backend directory is in the import path
sys.path.append(str(Path(__file__).resolve().parent))

from memory.memory_manager import MemoryManager
from agents.chat_agent import ChatAgent

WORKSPACE = Path(__file__).resolve().parent / "workspace"
manager = MemoryManager()


def clean_test_artifacts():
    print("Cleaning up workspace test artifacts...")
    # Remove files recursively from workspace
    for filename in ["auth.py", "database.py", "main.py", "database.db"]:
        for p in WORKSPACE.rglob(filename):
            if p.exists() and p.is_file():
                try:
                    p.unlink()
                except Exception:
                    pass

    # Remove any extra directories
    for foldername in ["fastapi_project"]:
        folder = WORKSPACE / foldername
        if folder.exists():
            try:
                shutil.rmtree(folder)
            except Exception:
                pass


def main():
    clean_test_artifacts()
    print("Clearing all vector store database collections...")
    manager.clear_all_memories()

    try:
        # Step 0: Setup project with a developer request
        print("\n=== Initial Setup: Create project and auth.py ===")
        setup_prompt = (
            "Create a file auth.py directly in the root of the workspace "
            "that implements JWT token creation for a FastAPI project using SQLite."
        )
        reply = ChatAgent.run(setup_prompt)
        print(f"Setup Complete. Reply:\n{reply}")

        # Verification that auth.py was created (using rglob for safety)
        auth_file = None
        for p in WORKSPACE.rglob("auth.py"):
            auth_file = p
            break

        assert auth_file is not None and auth_file.exists(), "auth.py was not created in the workspace!"
        print(f"Found created auth.py at: {auth_file}")

        # Test 1: Continue the project
        print("\n=== Test 1: Verify AI remembers previous work ('Continue the project') ===")
        search_res = manager.search("Continue the project")
        print(f"Memory Search Result:\n{search_res}")
        assert "auth.py" in search_res or "fastapi" in search_res.lower() or "sqlite" in search_res.lower(), \
            "Memory search failed to retrieve setup details!"
        print("-> Test 1 Passed!")

        # Test 2: Where is JWT implemented?
        print("\n=== Test 2: Query code implementation summary ===")
        search_res_2 = manager.search("Where is JWT implemented?")
        print(f"Memory Search Result:\n{search_res_2}")
        assert "auth.py" in search_res_2, "Memory search did not identify auth.py as the JWT provider!"
        print("-> Test 2 Passed!")

        # Test 3: Modify a file and verify memory updates
        print("\n=== Test 3: Modify auth.py and verify memory updates ===")
        # Get relative path of auth_file
        rel_path = auth_file.relative_to(WORKSPACE)
        modify_prompt = (
            f"Modify {rel_path} to add a print statement saying 'Token verified successfully' at the end."
        )
        reply_modify = ChatAgent.run(modify_prompt)
        print(f"Modification Reply:\n{reply_modify}")

        # Query updated memory
        search_res_3 = manager.search("Token verified successfully")
        print(f"Updated Memory Search Result:\n{search_res_3}")
        assert "auth.py" in search_res_3 or "verified" in search_res_3.lower(), \
            "Memory was not updated with the modified file's new content!"
        print("-> Test 3 Passed!")

        # Test 4: Ask what database is used
        print("\n=== Test 4: Ask what database the project uses ===")
        db_query = "What database does this project use?"
        reply_db = ChatAgent.run(db_query)
        print(f"Final Reply:\n{reply_db}")
        assert "sqlite" in reply_db.lower(), "AI failed to recall the database (SQLite) from project memory!"
        print("-> Test 4 Passed!")

        print("\n===============================")
        print("ALL MEMORY (V0.7) TESTS PASSED!")
        print("===============================")

    finally:
        clean_test_artifacts()


if __name__ == "__main__":
    main()
