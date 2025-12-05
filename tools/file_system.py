import os
import shutil
from typing import List, Optional, Dict, Any

def list_directory(dir_path: str, ignore: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Lists the names of files and subdirectories directly within a specified directory path.
    Can optionally ignore entries matching provided glob patterns (not fully implemented yet).
    Returns a dictionary with either 'files' (list of strings) or 'error' (string).
    """
    if not os.path.isdir(dir_path):
        return {"error": f"Directory not found: {dir_path}"}

    entries = []
    for entry in os.listdir(dir_path):
        # Basic ignore for now, full glob pattern matching would require a library like fnmatch
        if ignore and any(i in entry for i in ignore):
            continue
        entries.append(entry)
    return {"files": entries}

def read_file(file_path: str) -> Dict[str, Any]:
    """
    Reads and returns the content of a specified file.
    Returns a dictionary with either 'content' (string) or 'error' (string).
    """
    if not os.path.isfile(file_path):
        return {"error": f"File not found: {file_path}"}
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return {"content": content}
    except Exception as e:
        # Handle encoding errors or other file reading issues
        return {"error": f"Error reading file: {e}"}

def write_file(file_path: str, content: str):
    """
    Writes content to a specified file. Creates the file if it doesn't exist,
    overwrites it if it does.
    """
    try:
        dir_name = os.path.dirname(file_path)
        if dir_name: # Only create directory if dir_name is not empty
            os.makedirs(dir_name, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return {"success": True, "message": f"Successfully wrote to {file_path}"}
    except Exception as e:
        return {"success": False, "message": f"Error writing to file: {e}"}

def replace(file_path: str, old_string: str, new_string: str, expected_replacements: int = 1) -> dict:
    """
    Replaces text within a file.
    By default, replaces a single occurrence, but can replace multiple occurrences
    when `expected_replacements` is specified.
    """
    try:
        if not os.path.isfile(file_path):
            return {"success": False, "message": f"File not found: {file_path}"}

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        replacements_made = 0
        if expected_replacements == 1:
            if old_string not in content:
                return {"success": False, "message": f"Old string not found in file: {file_path}"}
            new_content = content.replace(old_string, new_string, 1)
            replacements_made = 1
        else:
            new_content = content.replace(old_string, new_string)
            replacements_made = content.count(old_string)
        
        if replacements_made != expected_replacements and expected_replacements != 0:
            return {"success": False, "message": f"Expected {expected_replacements} replacements, but made {replacements_made}."}

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return {"success": True, "message": f"Replaced {replacements_made} occurrence(s) in {file_path}"}

    except Exception as e:
        return {"success": False, "message": f"Error during replacement: {e}"}
