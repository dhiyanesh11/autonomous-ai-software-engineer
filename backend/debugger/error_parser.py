import re


class ErrorParser:

    @staticmethod
    def parse(stderr: str, stdout: str = "") -> dict | None:
        """
        Parses runtime or syntax tracebacks to extract file, line number, and error message.
        """
        output = (stderr or "") + "\n" + (stdout or "")

        # Search for file and line number patterns
        # e.g., File "workspace/hello.py", line 3
        matches = list(re.finditer(r'File "([^"]+)", line (\d+)', output))
        if not matches:
            matches = list(re.finditer(r"File '([^']+)', line (\d+)", output))

        if not matches:
            return None

        # Extract the last match (innermost exception point)
        last_match = matches[-1]
        file_path = last_match.group(1)
        line_number = int(last_match.group(2))

        # Extract the last non-empty line as the error message
        lines = [line.strip() for line in output.strip().split("\n") if line.strip()]
        error_message = lines[-1] if lines else "Unknown error occurred"

        return {
            "file": file_path,
            "line": line_number,
            "message": error_message
        }
