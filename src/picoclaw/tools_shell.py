"""Shell execution tool."""

import subprocess
from typing import Dict, Any
from picoclaw.tools import Tool


class ExecuteTool(Tool):
    """Execute a shell command."""

    # Dangerous commands to reject
    DANGEROUS_PATTERNS = [
        "rm -rf /",
        "rm -rf /*",
        ":(){ :|:& };:",  # fork bomb
        "mkfs",
        "dd if=/dev/zero",
        "del /f /s /q",
    ]

    def name(self) -> str:
        return "execute"

    def description(self) -> str:
        return "Execute a shell command and return stdout/stderr."

    def schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "command": {
                    "type": "string",
                    "description": "Shell command to execute",
                },
                "timeout": {
                    "type": "integer",
                    "description": "Timeout in seconds (default: 30)",
                    "default": 30,
                },
            },
            "required": ["command"],
        }

    def _is_safe(self, command: str) -> bool:
        """Check if command is safe to execute."""
        cmd_lower = command.lower()
        for pattern in self.DANGEROUS_PATTERNS:
            if pattern.lower() in cmd_lower:
                return False
        return True

    def execute(self, args: Dict[str, Any]) -> str:
        command = args.get("command", "")
        timeout = args.get("timeout", 30)

        if not self._is_safe(command):
            return "Error: Command rejected for safety reasons"

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            output = []
            if result.stdout:
                output.append(result.stdout)
            if result.stderr:
                output.append(f"stderr: {result.stderr}")
            if result.returncode != 0:
                output.append(f"Exit code: {result.returncode}")

            return "\n".join(output) if output else "Command executed successfully (no output)"
        except subprocess.TimeoutExpired:
            return f"Error: Command timed out after {timeout} seconds"
        except Exception as e:
            return f"Error executing command: {e}"
