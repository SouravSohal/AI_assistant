import subprocess
import shlex
from langchain_core.tools import tool

@tool
def execute_linux_command(command: str) -> str:
    """
    Executes a Linux bash command and returns the output.
    Useful for checking system status, monitoring memory, files, etc.
    """
    sensitive_commands = ['rm', 'sudo', 'reboot', 'shutdown', 'mkfs', 'dd']
    for cmd in sensitive_commands:
        if cmd in command.lower().split():
            # Wait for manual safety approval before proceeding
            # In headless environments, this would instead just reject it automatically.
            return f"Command rejected: '{cmd}' is a sensitive command and cannot be run autonomously."
            
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout
    except subprocess.TimeoutExpired:
        return "Command timed out after 10 seconds."
    except subprocess.CalledProcessError as e:
        return f"Command failed with error: {e.stderr}"
    except Exception as e:
        return f"Error executing command: {str(e)}"
