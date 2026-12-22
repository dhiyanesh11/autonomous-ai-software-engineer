import shutil
import json
import re
from pathlib import Path
from services.llm import LLMService
from debugger.error_parser import ErrorParser
from debugger.retry_manager import RetryManager
from tools.file_tools import safe_path, WORKSPACE
from services.tool_execution import execute_registered_tool


class DebuggerAgent:

    @staticmethod
    def debug_and_retry(tool_name: str, arguments: dict, failed_result: dict, task_description: str, on_event=None) -> dict:
        """
        Intercepts a failed command execution, parses the traceback,
        creates a backup, retrieves LLM fixes, updates the files,
        and retries execution until success or max retries are reached.
        """
        if on_event:
            on_event("agent_status", {"agent": "Debugger", "status": "running", "message": f"Self-healing tool '{tool_name}' failure..."})

        retry_manager = RetryManager(max_retries=3)
        current_result = failed_result
        backup_path = None
        target_path = None
        rel_path = None

        while retry_manager.can_retry():
            stdout = current_result.get("stdout", "")
            stderr = current_result.get("stderr", "")
            error_msg = current_result.get("error", "")

            # 1. Parse traceback details
            error_info = ErrorParser.parse(stderr, stdout)

            # Check if missing import (ModuleNotFoundError) is the root cause
            if error_info and "ModuleNotFoundError" in error_info["message"]:
                match = re.search(r"No module named '([^']+)'", error_info["message"])
                if match:
                    module_name = match.group(1)
                    print(f"  [Debugger] Missing module '{module_name}' detected. Installing via pip...")
                    pip_res = execute_registered_tool("run_pip", {"arguments": f"install {module_name}"})
                    if pip_res.get("success"):
                        current_result = execute_registered_tool(tool_name, arguments)
                        success = current_result.get("success", False) and current_result.get("exit_code", 0) == 0
                        retry_manager.record_attempt(error_info, f"Installed missing module: {module_name}", success)
                        if success:
                            print(f"  [Debugger] Successfully recovered after installing {module_name}!")
                            return current_result
                        continue

            # 2. Safely resolve path
            file_content = ""
            if error_info:
                try:
                    file_p = Path(error_info["file"]).resolve()
                    ws_p = WORKSPACE.resolve()

                    file_str = str(file_p).replace("\\", "/").lower()
                    ws_str = str(ws_p).replace("\\", "/").lower()

                    if file_str.startswith(ws_str):
                        rel_str = file_str[len(ws_str):].lstrip("/")
                        rel_path = Path(rel_str)
                        target_path = safe_path(str(rel_path))
                        if target_path.exists() and target_path.is_file():
                            file_content = target_path.read_text(encoding="utf-8")
                    else:
                        raise ValueError("File path is outside workspace sandbox.")
                except Exception as e:
                    print(f"  [Debugger Warning] Path resolution failed: {e}")
                    rel_path = None

            # 3. Create a backup file if not already created
            if rel_path and target_path and not backup_path:
                backup_path = target_path.with_name(target_path.name + ".bak")
                try:
                    shutil.copy2(target_path, backup_path)
                    print(f"  [Debugger] Created backup of {rel_path} at {backup_path.name}")
                except Exception as e:
                    print(f"  [Debugger Warning] Backup failed: {e}")
                    backup_path = None

            # 4. Generate LLM suggestions
            context_payload = {
                "task": task_description,
                "command": f"{tool_name} {json.dumps(arguments)}",
                "stdout": stdout,
                "stderr": stderr,
                "error_message": error_msg,
                "file": str(rel_path) if rel_path else "Unknown",
                "line": error_info["line"] if error_info else "Unknown",
                "source_code": file_content
            }

            system_prompt = (
                "You are an expert software developer and debugger. Analyze the error and code content.\n"
                "Your job is to identify the error, suggest a correction, and return ONLY the complete corrected file content.\n"
                "Do NOT include explanations, do NOT wrap the code in markdown blocks (e.g. do NOT use ```python ... ```), "
                "and do NOT add any conversational prefix or suffix."
            )

            user_prompt = (
                f"Please fix the execution failure.\n"
                f"Context Details:\n{json.dumps(context_payload, indent=2)}\n\n"
                f"Provide the complete corrected file content to fix the error."
            )

            print("  [Debugger] Querying LLM for code repair suggestions...")
            fix_response = LLMService.chat(system_prompt=system_prompt, user_prompt=user_prompt)

            # Clean markdown code blocks if present
            fixed_code = fix_response.strip()
            if fixed_code.startswith("```"):
                lines = fixed_code.split("\n")
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines[-1].startswith("```"):
                    lines = lines[:-1]
                fixed_code = "\n".join(lines)

            # Write code fix back to file
            fix_suggestion = f"Modified {rel_path} to resolve parsed error: {error_info['message'] if error_info else error_msg}"
            if rel_path and target_path:
                try:
                    target_path.write_text(fixed_code, encoding="utf-8")
                    print(f"  [Debugger] Wrote suggested code fix to {rel_path}")
                except Exception as e:
                    print(f"  [Debugger Error] Failed to write code fix: {e}")
                    if backup_path and backup_path.exists():
                        shutil.copy2(backup_path, target_path)
                        backup_path.unlink()
                    break
            else:
                print("  [Debugger] No specific code file found to modify.")

            # 5. Rerun the command
            print("  [Debugger] Rerunning command to verify fix...")
            current_result = execute_registered_tool(tool_name, arguments)

            success = current_result.get("success", False) and current_result.get("exit_code", 0) == 0
            retry_manager.record_attempt(error_info, fix_suggestion, success)

            if success:
                print("  [Debugger] Recovery completed successfully after fix!")
                if backup_path and backup_path.exists():
                    try:
                        backup_path.unlink()
                    except Exception:
                        pass
                return current_result

        # Reached limit without success - Rollback
        print(f"  [Debugger] Failed to resolve execution error after {retry_manager.attempts} attempts.")
        if backup_path and backup_path.exists() and target_path:
            try:
                shutil.copy2(backup_path, target_path)
                backup_path.unlink()
                print(f"  [Debugger] Rolled back {rel_path} to original state.")
            except Exception as e:
                print(f"  [Debugger Warning] Rollback failed: {e}")

        current_result["debugging_report"] = retry_manager.get_report()
        return current_result
