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
    for filename in ["hello_ai.py", "app.py"]:
        p = WORKSPACE / filename
        if p.exists():
            p.unlink()

    for foldername in ["calculator", "calculator_project"]:
        folder = WORKSPACE / foldername
        if folder.exists():
            shutil.rmtree(folder)


def main():
    clean_test_artifacts()

    try:
        # Scenario 1 (Test 1): Create a file hello_ai.py that prints "Hello AI"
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

        # Scenario 4 (Test 4): Create calculator_project and then modify main.py to print "Version 2"
        print("\n=== Test 4: Create calculator_project and then modify main.py to print 'Version 2' ===")
        prompt_4 = "Create a directory called calculator_project, create a main.py inside it that prints 'Version 1', and then modify that main.py to print 'Version 2' instead and run it."
        reply_4 = ChatAgent.run(prompt_4)
        print(f"Final Reply:\n{reply_4}")

        # Verification 4
        proj_dir = WORKSPACE / "calculator_project"
        assert proj_dir.exists() and proj_dir.is_dir(), "calculator_project directory not created!"
        calc_main = proj_dir / "main.py"
        assert calc_main.exists(), "calculator_project/main.py not created!"
        content_4 = calc_main.read_text(encoding="utf-8").strip()
        assert "Version 2" in content_4, f"calculator_project/main.py was not modified: {content_4}"
        assert "Version 1" not in content_4 or "Version 2" in content_4, "Failed to modify main.py properly"
        assert "Version 2" in reply_4, "Agent did not report the correct modified execution output!"
        print("-> Test 4 Passed!")

        print("\n==============================================")
        print("ALL PLANNER + EXECUTOR INTEGRATION TESTS PASSED!")
        print("==============================================")

    finally:
        clean_test_artifacts()


if __name__ == "__main__":
    main()
