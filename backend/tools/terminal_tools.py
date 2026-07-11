import subprocess
import time
import sys
import re
import shlex
from pathlib import Path
from .base import BaseTool
from .file_tools import safe_path, WORKSPACE
from config import settings


class TerminalTool(BaseTool):
    """
    Base class for terminal execution tools.
    Provides common subprocess running helper with timeouts and time measurement.
    """

    def _run_subprocess(self, cmd_args, shell=False):
        start_time = time.perf_counter()
        try:
            result = subprocess.run(
                cmd_args,
                shell=shell,
                capture_output=True,
                text=True,
                timeout=settings.COMMAND_TIMEOUT,
                cwd=WORKSPACE,
                encoding="utf-8",
                errors="replace"
            )
            elapsed = time.perf_counter() - start_time
            return {
                "success": True,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "exit_code": result.returncode,
                "execution_time": round(elapsed, 2)
            }
        except subprocess.TimeoutExpired as e:
            elapsed = time.perf_counter() - start_time
            stdout = e.stdout.decode("utf-8", errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
            stderr = e.stderr.decode("utf-8", errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
            return {
                "success": False,
                "error": f"Command timed out after {settings.COMMAND_TIMEOUT} seconds.",
                "stdout": stdout,
                "stderr": stderr,
                "execution_time": round(elapsed, 2)
            }
        except Exception as e:
            elapsed = time.perf_counter() - start_time
            return {
                "success": False,
                "error": str(e),
                "execution_time": round(elapsed, 2)
            }


class RunCommandTool(TerminalTool):
    name = "run_command"
    description = "Execute an arbitrary shell command on the local machine within the workspace."

    parameters = {
        "command": {
            "type": "string",
            "description": "The shell command to run."
        }
    }

    def execute(self, command):
        # Security check for blocked commands
        blocked = ["rm", "rmdir", "del", "format", "shutdown", "reboot"]
        for cmd in blocked:
            if re.search(rf"\b{cmd}\b", command, re.IGNORECASE):
                return {
                    "success": False,
                    "error": f"Command blocked for security reasons: contains blocked command '{cmd}'."
                }

        return self._run_subprocess(command, shell=True)


class RunPythonTool(TerminalTool):
    name = "run_python"
    description = "Run a Python script located within the workspace."

    parameters = {
        "script_path": {
            "type": "string",
            "description": "Relative path to the Python script."
        },
        "arguments": {
            "type": "string",
            "description": "Command-line arguments to pass to the script (optional).",
            "default": ""
        }
    }

    def execute(self, script_path, arguments=""):
        try:
            full_path = safe_path(script_path)
            if not full_path.exists():
                return {
                    "success": False,
                    "error": f"Python script not found: {script_path}"
                }
            if not full_path.is_file():
                return {
                    "success": False,
                    "error": f"Path is not a file: {script_path}"
                }
        except ValueError as e:
            return {
                "success": False,
                "error": f"Security validation error: {str(e)}"
            }

        cmd_args = [sys.executable, str(full_path)]
        if arguments:
            cmd_args.extend(shlex.split(arguments))

        return self._run_subprocess(cmd_args, shell=False)


class RunPipTool(TerminalTool):
    name = "run_pip"
    description = "Run a pip command to install or manage Python packages."

    parameters = {
        "arguments": {
            "type": "string",
            "description": "Arguments to pass to pip (e.g. 'install requests')."
        }
    }

    def execute(self, arguments):
        cmd_args = [sys.executable, "-m", "pip"]
        if arguments:
            cmd_args.extend(shlex.split(arguments))

        return self._run_subprocess(cmd_args, shell=False)


class RunNpmTool(TerminalTool):
    name = "run_npm"
    description = "Run an npm command in the workspace directory."

    parameters = {
        "arguments": {
            "type": "string",
            "description": "Arguments to pass to npm (e.g. 'install', 'run build')."
        }
    }

    def execute(self, arguments):
        npm_bin = "npm.cmd" if sys.platform == "win32" else "npm"
        cmd_args = [npm_bin]
        if arguments:
            cmd_args.extend(shlex.split(arguments))

        return self._run_subprocess(cmd_args, shell=False)


class RunGitTool(TerminalTool):
    name = "run_git"
    description = "Run a git command in the workspace directory."

    parameters = {
        "arguments": {
            "type": "string",
            "description": "Arguments to pass to git (e.g. 'status', 'diff')."
        }
    }

    def execute(self, arguments):
        cmd_args = ["git"]
        if arguments:
            cmd_args.extend(shlex.split(arguments))

        return self._run_subprocess(cmd_args, shell=False)
