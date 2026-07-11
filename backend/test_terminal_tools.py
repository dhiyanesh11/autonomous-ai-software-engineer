import sys
from pathlib import Path
import json

# Ensure backend directory is in the import path
sys.path.append(str(Path(__file__).resolve().parent))

from tools.manager import ToolManager
from config import settings

manager = ToolManager()


def test_tool(tool_name, arguments):
    print(f"\n--- Testing tool '{tool_name}' with args: {arguments} ---")
    result = manager.execute(tool_name, arguments)
    print(json.dumps(result, indent=2))
    return result


def main():
    # 1. Test run_command (Echo)
    res = test_tool("run_command", {"command": "echo Hello Terminal"})
    assert res.get("success") is True
    assert "Hello Terminal" in res.get("stdout")
    assert res.get("execution_time") is not None

    # 2. Test run_command (Blocked Command - del)
    res = test_tool("run_command", {"command": "del file.txt"})
    assert res.get("success") is False
    assert "blocked" in res.get("error").lower()

    # 3. Test run_command (Blocked Command - rm)
    res = test_tool("run_command", {"command": "rm -rf /some/path"})
    assert res.get("success") is False
    assert "blocked" in res.get("error").lower()

    # 4. Test run_python (Running hello.py)
    res = test_tool("run_python", {"script_path": "hello.py"})
    assert res.get("success") is True
    assert "Hello, World!" in res.get("stdout").strip()

    # 5. Test run_python (Running hello2.py)
    res = test_tool("run_python", {"script_path": "hello2.py"})
    assert res.get("success") is True
    assert "Hi from AI" in res.get("stdout").strip()

    # 6. Test run_python (Script not found)
    res = test_tool("run_python", {"script_path": "non_existent_script.py"})
    assert res.get("success") is False
    assert "not found" in res.get("error").lower()

    # 7. Test run_python (Directory traversal attempt)
    res = test_tool("run_python", {"script_path": "../invalid.py"})
    assert res.get("success") is False
    assert "access denied" in res.get("error").lower() or "security" in res.get("error").lower()

    # 8. Test run_pip
    res = test_tool("run_pip", {"arguments": "--version"})
    assert res.get("success") is True
    assert "pip" in res.get("stdout").lower()

    # 9. Test run_npm
    res = test_tool("run_npm", {"arguments": "--version"})
    assert res.get("success") is True

    # 10. Test run_git
    res = test_tool("run_git", {"arguments": "status"})
    assert res.get("success") is True

    # 11. Test timeout functionality
    # Temporarily set command timeout to 1 second
    original_timeout = settings.COMMAND_TIMEOUT
    settings.COMMAND_TIMEOUT = 1
    
    # We will write a small python script that sleeps for 3 seconds
    manager.execute("write_file", {"path": "sleep_test.py", "content": "import time\ntime.sleep(3)\nprint('Done sleeping')"})
    
    try:
        res = test_tool("run_python", {"script_path": "sleep_test.py"})
        assert res.get("success") is False
        assert "timed out" in res.get("error").lower()
    finally:
        # Clean up and restore timeout
        settings.COMMAND_TIMEOUT = original_timeout
        manager.execute("delete_file", {"path": "sleep_test.py"})

    print("\n==============================")
    print("ALL TERMINAL TOOLS TESTS PASSED!")
    print("==============================")


if __name__ == "__main__":
    main()
