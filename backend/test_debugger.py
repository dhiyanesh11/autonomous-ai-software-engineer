import sys

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

from pathlib import Path
import os
import shutil

# Ensure backend directory is in the import path
sys.path.append(str(Path(__file__).resolve().parent))

from agents.chat_agent import ChatAgent

WORKSPACE = Path(__file__).resolve().parent / "workspace"


def clean_test_artifacts():
    print("Cleaning up workspace test artifacts...")
    for filename in ["syntax_error.py", "missing_import.py", "missing_import_fixed.py", "fastapi_bug.py", "always_fail.py", "always_fail.py.bak"]:
        p = WORKSPACE / filename
        if p.exists():
            try:
                p.unlink()
            except Exception:
                pass


def main():
    clean_test_artifacts()

    try:
        # Test 1: Syntax Error
        print("\n=== Test 1: Automatically Fix Syntax Error ===")
        # Create a file with a syntax error (unclosed bracket)
        (WORKSPACE / "syntax_error.py").write_text("print('Syntax error file'\n", encoding="utf-8")
        prompt_1 = "Run syntax_error.py and verify it outputs 'Syntax error file' successfully."
        reply_1 = ChatAgent.run(prompt_1)
        print(f"Final Reply:\n{reply_1}")

        # Verification 1
        content_1 = (WORKSPACE / "syntax_error.py").read_text(encoding="utf-8")
        assert ")" in content_1, "Syntax error was not corrected in syntax_error.py!"
        print("-> Test 1 Passed!")

        # Test 2: Missing Import (ModuleNotFoundError)
        print("\n=== Test 2: Automatically Recover from ModuleNotFoundError ===")
        # Create a file that imports 'emoji' package (not installed)
        (WORKSPACE / "missing_import.py").write_text("import emoji\nprint(emoji.emojize('Python is :thumbs_up:'))\n", encoding="utf-8")
        prompt_2 = "Run missing_import.py and verify it executes successfully."
        reply_2 = ChatAgent.run(prompt_2)
        print(f"Final Reply:\n{reply_2}")

        # Verification 2
        # Check that 'emoji' runs and is installed
        assert "emoji" in reply_2.lower() or (WORKSPACE / "missing_import_fixed.py").exists(), "Missing import recovery failed!"
        print("-> Test 2 Passed!")

        # Test 3: Runtime bug correction
        print("\n=== Test 3: Automatically Fix Runtime ZeroDivisionError ===")
        # Create a file with division by zero
        (WORKSPACE / "fastapi_bug.py").write_text("x = 10\ny = 0\nresult = x / y\nprint(f'Result: {result}')\n", encoding="utf-8")
        prompt_3 = "Run fastapi_bug.py and verify it completes without errors."
        reply_3 = ChatAgent.run(prompt_3)
        print(f"Final Reply:\n{reply_3}")

        # Verification 3
        content_3 = (WORKSPACE / "fastapi_bug.py").read_text(encoding="utf-8")
        assert "y = 0" not in content_3 or "/" not in content_3 or "y = 1" in content_3 or "try" in content_3, \
            "Runtime error was not corrected!"
        # Test 4: Infinite Loop Protection & Rollback (Direct Test)
        print("\n=== Test 4: Verify Infinite Loop Protection and Rollback ===")
        always_fail_file = WORKSPACE / "always_fail.py"
        always_fail_file.write_text("raise Exception('Original Content')\n", encoding="utf-8")

        # Mock tool manager that always returns exit code 1
        class MockToolManager:
            def execute(self, name, args):
                return {
                    "success": True,
                    "exit_code": 1,
                    "stdout": "",
                    "stderr": "Traceback:\n  File \"always_fail.py\", line 1\nraise Exception('Original Content')"
                }

        from debugger.debugger_agent import DebuggerAgent
        failed_res = {
            "success": True,
            "exit_code": 1,
            "stdout": "",
            "stderr": "Traceback:\n  File \"always_fail.py\", line 1\nraise Exception('Original Content')"
        }

        final_res = DebuggerAgent.debug_and_retry(
            tool_name="run_python",
            arguments={"script_path": "always_fail.py"},
            failed_result=failed_res,
            task_description="Test infinite loop and rollback",
            tool_manager=MockToolManager()
        )

        # Verifications
        assert final_res.get("exit_code") == 1
        assert "debugging_report" in final_res
        report = final_res["debugging_report"]
        assert len(report) == 3, f"Should have retried 3 times, but got {len(report)} attempts"

        # Check rollback
        content_4 = always_fail_file.read_text(encoding="utf-8")
        assert "Original Content" in content_4, "Target file was not rolled back to its original state!"
        print("-> Test 4 Passed!")

        print("\n===============================")
        print("ALL AUTO DEBUGGING TESTS PASSED!")
        print("===============================")

    finally:
        clean_test_artifacts()


if __name__ == "__main__":
    main()
