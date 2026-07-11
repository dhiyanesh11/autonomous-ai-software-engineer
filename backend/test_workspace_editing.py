import sys
from pathlib import Path
import os
import shutil

# Ensure backend directory is in the import path
sys.path.append(str(Path(__file__).resolve().parent))

from agents.chat_agent import ChatAgent

WORKSPACE = Path(__file__).resolve().parent / "workspace"


def clean_test_artifacts():
    print("Cleaning up workspace test artifacts...")
    for filename in ["hello_ai.py", "app.py", "requirements_test.txt"]:
        p = WORKSPACE / filename
        if p.exists():
            p.unlink()

    calculator_dir = WORKSPACE / "calculator"
    if calculator_dir.exists():
        shutil.rmtree(calculator_dir)


def main():
    clean_test_artifacts()

    try:
        # Scenario 1 (Test 1): Create hello_ai.py that prints "Hello AI"
        print("\n=== Test 1: Create hello_ai.py that prints Hello AI ===")
        prompt_1 = "Create a script hello_ai.py that prints 'Hello AI'."
        reply_1 = ChatAgent.run(prompt_1)
        print(f"Final Reply:\n{reply_1}")

        # Verification 1
        file_1 = WORKSPACE / "hello_ai.py"
        assert file_1.exists(), "hello_ai.py was not created!"
        content_1 = file_1.read_text(encoding="utf-8").strip()
        assert "Hello AI" in content_1, f"Incorrect contents in hello_ai.py: {content_1}"
        print("-> Test 1 Passed!")

        # Scenario 2 (Test 2): Create calculator project
        print("\n=== Test 2: Create a project called calculator with main.py and utils.py ===")
        prompt_2 = "Create a directory called calculator, and inside it create main.py and utils.py."
        reply_2 = ChatAgent.run(prompt_2)
        print(f"Final Reply:\n{reply_2}")

        # Verification 2
        calc_dir = WORKSPACE / "calculator"
        assert calc_dir.exists() and calc_dir.is_dir(), "calculator directory not created!"
        assert (calc_dir / "main.py").exists(), "calculator/main.py not created!"
        assert (calc_dir / "utils.py").exists(), "calculator/utils.py not created!"
        print("-> Test 2 Passed!")

        # Scenario 3 (Test 3): Create app.py and run it
        print("\n=== Test 3: Create app.py and run it ===")
        prompt_3 = "Create a file named app.py that prints 'App is running!', run it, and tell me the output."
        reply_3 = ChatAgent.run(prompt_3)
        print(f"Final Reply:\n{reply_3}")

        # Verification 3
        file_3 = WORKSPACE / "app.py"
        assert file_3.exists(), "app.py not created!"
        assert "App is running!" in reply_3, "Agent did not report correct execution output!"
        print("-> Test 3 Passed!")

        # Scenario 4 (Test 4): Create requirements_test.txt and install it
        print("\n=== Test 4: Create requirements_test.txt with requests and install it ===")
        prompt_4 = "Create a file requirements_test.txt containing 'requests', and install it using pip."
        reply_4 = ChatAgent.run(prompt_4)
        print(f"Final Reply:\n{reply_4}")

        # Verification 4
        file_4 = WORKSPACE / "requirements_test.txt"
        assert file_4.exists(), "requirements_test.txt not created!"
        assert "requests" in file_4.read_text(encoding="utf-8"), "requirements_test.txt does not contain requests!"
        print("-> Test 4 Passed!")

        # Scenario 5 (Test 5): Read hello_ai.py, append/modify it, run it, and verify output
        print("\n=== Test 5: Workspace Editing - Read, modify, and run hello_ai.py ===")
        prompt_5 = "Read hello_ai.py, modify it to add a second print statement saying 'Hello AI Edited', run the script, and verify the output."
        reply_5 = ChatAgent.run(prompt_5)
        print(f"Final Reply:\n{reply_5}")

        # Verification 5
        content_5 = file_1.read_text(encoding="utf-8")
        assert "Hello AI Edited" in content_5, "hello_ai.py was not modified correctly!"
        assert "Hello AI Edited" in reply_5, "Agent did not report the correct edited output!"
        print("-> Test 5 Passed!")

        print("\n==========================================")
        print("ALL WORKSPACE CODE GENERATION TESTS PASSED!")
        print("==========================================")

    finally:
        clean_test_artifacts()


if __name__ == "__main__":
    main()
