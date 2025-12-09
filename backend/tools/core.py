import os
import subprocess
from .registry import Tool, registry

PROJECT_ROOT = os.path.abspath(os.getcwd())

def validate_path(path):
    """Ensure path is within project root."""
    if os.path.isabs(path):
        abs_path = os.path.abspath(path)
    else:
        abs_path = os.path.abspath(os.path.join(PROJECT_ROOT, path))
    
    # Ensure we don't match partial prefixes (e.g. /root vs /root_backup)
    if abs_path != PROJECT_ROOT and not abs_path.startswith(os.path.join(PROJECT_ROOT, "")):
        raise ValueError(f"Access denied: Path '{path}' is outside the project root.")
    return abs_path

def list_files(path="."):
    """List files in a directory."""
    try:
        safe_path = validate_path(path)
        return str(os.listdir(safe_path))
    except Exception as e:
        return str(e)

def list_folders(path="."):
    """List subdirectories in a directory."""
    try:
        safe_path = validate_path(path)
        items = os.listdir(safe_path)
        folders = [item for item in items if os.path.isdir(os.path.join(safe_path, item))]
        return str(folders)
    except Exception as e:
        return str(e)

def read_file(path):
    """Read the content of a file."""
    try:
        safe_path = validate_path(path)
        with open(safe_path, 'r') as f:
            return f.read()
    except Exception as e:
        return str(e)

def write_file(path, content):
    """Write content to a file."""
    try:
        safe_path = validate_path(path)
        # Ensure directory exists
        os.makedirs(os.path.dirname(safe_path), exist_ok=True)
        with open(safe_path, 'w') as f:
            f.write(content)
        return f"Successfully wrote to {path}"
    except Exception as e:
        return str(e)

def run_command(command):
    """Run a shell command."""
    forbidden_commands = ["rm", "sudo", "mv", "dd", "mkfs", "shutdown", "reboot", "chmod", "chown"]
    
    # Normalize command to check for forbidden words
    # Replace common separators with spaces to isolate commands
    check_cmd = command.replace(";", " ").replace("&", " ").replace("|", " ")
    tokens = check_cmd.split()
    
    for token in tokens:
        if token in forbidden_commands:
            return f"Security Error: Command '{token}' is forbidden."

    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
    except Exception as e:
        return str(e)

def reload_tools():
    """Reload all tools from the tools directory."""
    tools_dir = os.path.dirname(os.path.abspath(__file__))
    registry.load_tools_from_folder(tools_dir)
    return "Tools reloaded successfully."

def get_tools():
    return [
        Tool(
            name="list_files",
            func=list_files,
            description="List files in a directory. Args: path (default '.')",
            parameters={"type": "object", "properties": {"path": {"type": "string"}}}
        ),
        Tool(
            name="list_folders",
            func=list_folders,
            description="List subdirectories in a directory. Args: path (default '.')",
            parameters={"type": "object", "properties": {"path": {"type": "string"}}}
        ),
        Tool(
            name="read_file",
            func=read_file,
            description="Read a file. Args: path",
            parameters={"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}
        ),
        Tool(
            name="write_file",
            func=write_file,
            description="Write to a file. Args: path, content",
            parameters={"type": "object", "properties": {"path": {"type": "string"}, "content": {"type": "string"}}, "required": ["path", "content"]}
        ),
        Tool(
            name="run_command",
            func=run_command,
            description="Run a shell command. Args: command",
            parameters={"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}
        ),
        Tool(
            name="reload_tools",
            func=reload_tools,
            description="Reload the tools registry. Use this after creating a new tool file.",
            parameters={"type": "object", "properties": {}}
        )
    ]
