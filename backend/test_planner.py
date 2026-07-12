import sys
from pathlib import Path
import json

# Ensure backend directory is in the import path
sys.path.append(str(Path(__file__).resolve().parent))

from agents.planner_agent import PlannerAgent


def test_planner_prompt(prompt):
    print(f"\n==========================================")
    print(f"Testing Prompt: '{prompt}'")
    print(f"==========================================")
    try:
        plan = PlannerAgent.create_plan(prompt)
        print("Planner Output:")
        print(json.dumps(plan, indent=2))
        
        # Verify structure
        assert isinstance(plan, dict), "Output must be a dictionary"
        assert "tasks" in plan, "Output must contain a 'tasks' key"
        assert isinstance(plan["tasks"], list), "'tasks' must be a list"
        
        for task in plan["tasks"]:
            assert isinstance(task, dict), "Each task must be a dictionary"
            assert "id" in task, "Task must have an 'id' field"
            assert "description" in task, "Task must have a 'description' field"
            assert "status" in task, "Task must have a 'status' field"
            assert task["status"] == "pending", "Initial task status must be 'pending'"
            
        print("-> Plan verification successful!")
        return True
    except Exception as e:
        print(f"-> Test failed: {e}")
        return False


def main():
    prompts = [
        "Create a Flask API.",
        "Add JWT authentication.",
        "Fix the syntax error in hello.py."
    ]
    
    success = True
    for prompt in prompts:
        res = test_planner_prompt(prompt)
        if not res:
            success = False
            
    if success:
        print("\n===============================")
        print("ALL PLANNER UNIT TESTS PASSED!")
        print("===============================")
    else:
        print("\n===============================")
        print("SOME PLANNER UNIT TESTS FAILED!")
        print("===============================")
        sys.exit(1)


if __name__ == "__main__":
    main()
