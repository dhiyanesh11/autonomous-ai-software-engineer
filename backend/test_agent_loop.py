import sys
from pathlib import Path

# Ensure backend directory is in the import path
sys.path.append(str(Path(__file__).resolve().parent))

from agents.chat_agent import ChatAgent

print("Running test agent loop...")
user_message = "List the files in the workspace, then read hello.py, and finally tell me what is printed."
reply = ChatAgent.run(user_message)

print("\n--- FINAL REPLY ---")
print(reply)
