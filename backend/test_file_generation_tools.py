import sys
from pathlib import Path
import json

# Ensure backend directory is in the import path
sys.path.append(str(Path(__file__).resolve().parent))

from tools.manager import ToolManager

manager = ToolManager()


def test_tool(tool_name, arguments):
    print(f"\n--- Testing tool '{tool_name}' with args: {arguments} ---")
    result = manager.execute(tool_name, arguments)
    print(json.dumps(result, indent=2))
    return result


def main():
    # 1. Test check path_exists on existing hello.py
    res = test_tool("path_exists", {"path": "hello.py"})
    assert res.get("success") is True
    assert res.get("exists") is True
    assert res.get("is_file") is True
    assert res.get("is_dir") is False

    # 2. Test check path_exists on non-existent path
    res = test_tool("path_exists", {"path": "some_fake_dir"})
    assert res.get("success") is True
    assert res.get("exists") is False

    # 3. Test create_directory
    res = test_tool("create_directory", {"path": "test_dir"})
    assert res.get("success") is True

    # 4. Test check path_exists on created directory
    res = test_tool("path_exists", {"path": "test_dir"})
    assert res.get("success") is True
    assert res.get("exists") is True
    assert res.get("is_file") is False
    assert res.get("is_dir") is True

    # 5. Clean up created directory
    # (Since we don't have delete_directory tool, we can use run_command or pathlib directly)
    workspace_dir = Path(__file__).resolve().parent / "workspace"
    test_path = workspace_dir / "test_dir"
    if test_path.exists():
        test_path.rmdir()

    # 6. Verify it is deleted
    res = test_tool("path_exists", {"path": "test_dir"})
    assert res.get("success") is True
    assert res.get("exists") is False

    print("\n==============================")
    print("ALL NEW SCOPING TOOLS TESTS PASSED!")
    print("==============================")


if __name__ == "__main__":
    main()
