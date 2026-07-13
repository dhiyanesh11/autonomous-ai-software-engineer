import json
from pathlib import Path
from services.llm import LLMService
from reviewer.review_prompt import REVIEW_SYSTEM_PROMPT
from reviewer.review_report import ReviewReport
from tools.file_tools import safe_path, WORKSPACE
from memory.memory_manager import MemoryManager


class ReviewerAgent:

    @staticmethod
    def review_and_improve(modified_files: set, tool_manager) -> str:
        """
        Reviews only modified files, automatically applies safe improvements,
        generates the final report, and updates code memories.
        """
        all_issues = []
        files_reviewed = 0
        memory_manager = MemoryManager()
        fixed_files = set()

        for file_path_str in sorted(modified_files):
            try:
                # Resolve path safely relative to WORKSPACE
                target_path = safe_path(file_path_str)
                if not target_path.exists() or not target_path.is_file():
                    continue

                file_rel = target_path.resolve().relative_to(WORKSPACE.resolve())

                files_reviewed += 1
                file_content = target_path.read_text(encoding="utf-8")

                print(f"  [Reviewer] Inspecting {file_rel}...")

                # 2. Get review issues from LLM
                user_prompt = f"Code file: {file_rel}\nContent:\n{file_content}\n\nPlease review this file."
                response = LLMService.chat(system_prompt=REVIEW_SYSTEM_PROMPT, user_prompt=user_prompt)

                # Clean markdown blocks if present
                clean_res = response.strip()
                if clean_res.startswith("```"):
                    lines = clean_res.split("\n")
                    if lines[0].startswith("```"):
                        lines = lines[1:]
                    if lines[-1].startswith("```"):
                        lines = lines[:-1]
                    clean_res = "\n".join(lines).strip()

                try:
                    data = json.loads(clean_res)
                    file_issues = data.get("issues", [])
                except Exception as e:
                    print(f"  [Reviewer Warning] Failed to parse review JSON for {file_rel}: {e}")
                    file_issues = []

                # 3. Apply safe fixes
                FRAMEWORK_VARS = {"app", "db", "engine", "router", "Base", "SessionLocal",
                                   "metadata", "settings", "client", "server"}
                file_modified = False
                for issue in file_issues:
                    issue["file"] = str(file_rel)
                    is_safe = issue.get("is_safe_to_auto_fix") or False

                    # Ensure type conversion if LLM returned string representation of boolean
                    if isinstance(is_safe, str):
                        is_safe = is_safe.lower() == "true"

                    # Hard guard: never auto-fix issues that mention framework entry-point variables
                    description_lower = issue.get("description", "").lower()
                    if any(var in description_lower for var in FRAMEWORK_VARS):
                        is_safe = False

                    if is_safe:
                        print(f"  [Reviewer] Applying safe fix: {issue['description']}")
                        # Query LLM to apply the specific improvement
                        fix_system_prompt = (
                            "You are an expert code refactoring tool. Your task is to apply a code correction to the provided file.\n"
                            "Return ONLY the complete corrected file content. Do NOT include markdown code blocks (e.g. ```python), "
                            "do NOT add any conversational explanation or prefixes/suffixes."
                        )
                        fix_user_prompt = (
                            f"File Path: {file_rel}\n"
                            f"Original Content:\n{file_content}\n\n"
                            f"Improvement to apply: {issue['suggestion']}\n\n"
                            f"Provide the corrected file content."
                        )

                        fixed_response = LLMService.chat(system_prompt=fix_system_prompt, user_prompt=fix_user_prompt)

                        # Clean markdown
                        fixed_code = fixed_response.strip()
                        if fixed_code.startswith("```"):
                            lines = fixed_code.split("\n")
                            if lines[0].startswith("```"):
                                lines = lines[1:]
                            if lines[-1].startswith("```"):
                                lines = lines[:-1]
                            fixed_code = "\n".join(lines)

                        try:
                            target_path.write_text(fixed_code, encoding="utf-8")
                            file_content = fixed_code
                            file_modified = True
                            issue["automatically_fixed"] = True
                        except Exception as write_err:
                            print(f"  [Reviewer Error] Failed to write fix to {file_rel}: {write_err}")
                            issue["automatically_fixed"] = False
                    else:
                        issue["automatically_fixed"] = False

                    all_issues.append(issue)

                if file_modified:
                    fixed_files.add(str(file_rel))

            except Exception as e:
                print(f"  [Reviewer Warning] Error reviewing file: {e}")

        # 4. Update memory summaries for any modified files
        for fixed_f in fixed_files:
            try:
                memory_manager.update_file_summary(fixed_f)
            except Exception as e:
                print(f"  [Reviewer Warning] Failed to update summary for {fixed_f}: {e}")

        # 5. Generate and return report
        report = ReviewReport.generate(files_reviewed, all_issues)
        print(f"\n{report}")
        return report
