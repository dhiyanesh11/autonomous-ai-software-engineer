from tools.manager import ToolManager

manager = ToolManager()

print(manager.execute(
    "list_files",
    {}
))

print(manager.execute(
    "read_file",
    {
        "path": "hello.py"
    }
))

print(manager.execute(
    "write_file",
    {
        "path": "new.py",
        "content": "print('AI Created')"
    }
))

print(manager.execute(
    "read_file",
    {
        "path": "new.py"
    }
))

print(manager.execute(
    "delete_file",
    {
        "path": "new.py"
    }
))