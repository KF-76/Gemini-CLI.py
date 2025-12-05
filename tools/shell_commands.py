import subprocess
import os
from typing import Dict, Any, Optional

def run_shell_command(command: str, dir_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Executes a given shell command using subprocess.
    """
    try:
        # Resolve dir_path against the current working directory if it's relative
        if dir_path:
            resolved_dir_path = os.path.abspath(dir_path)
            if not os.path.isdir(resolved_dir_path):
                return {"error": f"Directory not found: {dir_dir_path}"}
        else:
            resolved_dir_path = os.getcwd()

        # Execute the command
        process = subprocess.run(
            command,
            shell=True, # DANGER: This makes it vulnerable to shell injection if `command` is untrusted.
                        # The MainProcessor's confirmation step is CRUCIAL here.
            capture_output=True,
            text=True,
            cwd=resolved_dir_path
        )

        return {
            "command": command,
            "dir_path": resolved_dir_path,
            "stdout": process.stdout,
            "stderr": process.stderr,
            "returncode": process.returncode
        }
    except Exception as e:
        return {"error": f"Failed to execute command '{command}': {e}"}
