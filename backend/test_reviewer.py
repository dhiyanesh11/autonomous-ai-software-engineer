import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

from pathlib import Path
import os

# Ensure backend directory is in the import path
sys.path.append(str(Path(__file__).resolve().parent))

from agents.chat_agent import ChatAgent

WORKSPACE = Path(__file__).resolve().parent / "workspace"


def clean_test_artifacts():
    print("Cleaning up workspace test artifacts...")
    for filename in ["best_practice.py", "unused_imports.py", "secrets.py", "duplicate.py", "project.py"]:
        p = WORKSPACE / filename
        if p.exists():
            try:
                p.unlink()
            except Exception:
                pass


def main():
    clean_test_artifacts()

    try:
        # Test 1: Best Practice (for i in range(len(arr)))
        print("\n=== Test 1: Best Practice Auto-Refactoring ===")
        code_1 = (
            "def print_elements(arr):\n"
            "    for i in range(len(arr)):\n"
            "        print(f'Index {i} has element {arr[i]}')\n"
        )
        (WORKSPACE / "best_practice.py").write_text(code_1, encoding="utf-8")

        prompt_1 = "Add a comment '# Verified' at the end of best_practice.py, then run it."
        reply_1 = ChatAgent.run(prompt_1)
        print(f"Final Reply:\n{reply_1}")

        # Verification 1: Check that enumerate was added
        content_1 = (WORKSPACE / "best_practice.py").read_text(encoding="utf-8")
        print(f"Updated File Content:\n{content_1}")
        assert "enumerate" in content_1, "Best practice auto-refactoring failed to introduce enumerate!"
        print("-> Test 1 Passed!")

        # Test 2: Unused Imports
        print("\n=== Test 2: Remove Unused Imports ===")
        code_2 = (
            "import requests\n"
            "import os\n"
            "print(os.getcwd())\n"
        )
        (WORKSPACE / "unused_imports.py").write_text(code_2, encoding="utf-8")

        prompt_2 = "Add a comment '# Verified' at the end of unused_imports.py, then run it."
        reply_2 = ChatAgent.run(prompt_2)
        print(f"Final Reply:\n{reply_2}")

        # Verification 2: Check that requests is removed but os is kept
        content_2 = (WORKSPACE / "unused_imports.py").read_text(encoding="utf-8")
        print(f"Updated File Content:\n{content_2}")
        assert "import requests" not in content_2, "Unused import 'requests' was not removed!"
        assert "import os" in content_2 or "os" in content_2, "Required import 'os' was incorrectly removed!"
        print("-> Test 2 Passed!")

        # Test 3: Hardcoded Secrets
        print("\n=== Test 3: Flag Hardcoded Secrets (Suggestion Only) ===")
        code_3 = (
            "def connect_db():\n"
            "    password = 'admin123'\n"
            "    print('Connected to database with password:', password)\n"
        )
        (WORKSPACE / "secrets.py").write_text(code_3, encoding="utf-8")

        prompt_3 = "Add a comment '# Verified' at the end of secrets.py, then run it."
        reply_3 = ChatAgent.run(prompt_3)
        print(f"Final Reply:\n{reply_3}")

        # Verification 3: The secret should NOT be modified because it is unsafe to auto-fix
        content_3 = (WORKSPACE / "secrets.py").read_text(encoding="utf-8")
        print(f"Updated File Content:\n{content_3}")
        assert "admin123" in content_3, "Hardcoded secret was incorrectly automatically modified!"
        assert "secret" in reply_3.lower() or "password" in reply_3.lower() or "admin123" in reply_3, \
            "Hardcoded secret was not flagged in the report!"
        print("-> Test 3 Passed!")

        # Test 4: Duplicate Code Recommendation
        print("\n=== Test 4: Duplicate Code Recommendation ===")
        code_4 = (
            "def calculate_area_square(side):\n"
            "    res = side * side\n"
            "    return res\n\n"
            "def get_square_area(side):\n"
            "    res = side * side\n"
            "    return res\n"
        )
        (WORKSPACE / "duplicate.py").write_text(code_4, encoding="utf-8")

        prompt_4 = "Add a comment '# Verified' at the end of duplicate.py, then run it."
        reply_4 = ChatAgent.run(prompt_4)
        print(f"Final Reply:\n{reply_4}")

        # Verification 4: Duplicate code should be flagged but not auto-removed since it's logical refactoring
        assert "duplicate" in reply_4.lower() or "calculate_area" in reply_4.lower() or "get_square_area" in reply_4.lower() or "square" in reply_4.lower(), \
            "Duplicate code was not flagged in the review report!"
        print("-> Test 4 Passed!")

        # Test 5: Full Project Formatting and Memory Sync
        print("\n=== Test 5: Complete Project Quality Review & Memory Sync ===")
        code_5 = (
            "import math\n"
            "import unused_lib\n"
            "def my_func(a):\n"
            "    x = 10\n"
            "    if a == True:\n"
            "        return math.sqrt(100)\n"
            "    return 0\n"
        )
        (WORKSPACE / "project.py").write_text(code_5, encoding="utf-8")

        prompt_5 = "Add a comment '# Verified' at the end of project.py, then run it."
        reply_5 = ChatAgent.run(prompt_5)
        print(f"Final Reply:\n{reply_5}")

        # Verification 5
        content_5 = (WORKSPACE / "project.py").read_text(encoding="utf-8")
        print(f"Updated File Content:\n{content_5}")
        assert "if a:" in content_5 or "if a == True" not in content_5 or "unused_lib" not in content_5, \
            "Complete project quality auto-refactoring failed!"
        print("-> Test 5 Passed!")

        print("\n===============================")
        print("ALL CODE REVIEW TESTS PASSED!")
        print("===============================")

    finally:
        clean_test_artifacts()


if __name__ == "__main__":
    main()
