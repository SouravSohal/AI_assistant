import os
from langchain_core.tools import tool

@tool
def read_file(filepath: str) -> str:
    """
    Reads the content of a local file.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file {filepath}: {str(e)}"

@tool
def write_file(filepath: str, content: str) -> str:
    """
    Writes text content to a local file. Overwrites if it exists.
    """
    try:
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote to {filepath}"
    except Exception as e:
        return f"Error writing to file {filepath}: {str(e)}"
