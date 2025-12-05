import os
import json
from typing import List, Dict, Any, Optional

# Define a default workspace directory relative to the project root
# In a real application, this would be user-configurable or OS-specific
DEFAULT_WORKSPACE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "workspace")

def get_workspace_path(filename: str) -> str:
    """Constructs a full path within the workspace directory."""
    if not os.path.exists(DEFAULT_WORKSPACE_DIR):
        os.makedirs(DEFAULT_WORKSPACE_DIR)
    return os.path.join(DEFAULT_WORKSPACE_DIR, filename)

def load_session_history(session_id: str) -> List[Dict[str, Any]]:
    """
    Loads conversational session history from a JSONL file in the workspace directory.
    """
    file_path = get_workspace_path(f"{session_id}.jsonl")
    history = []
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    history.append(json.loads(line))
                except json.JSONDecodeError:
                    # Handle malformed lines gracefully, e.g., log a warning
                    pass
    return history

def save_session_history(session_id: str, history: List[Dict[str, Any]]):
    """
    Saves conversational session history to a JSONL file in the workspace directory.
    """
    file_path = get_workspace_path(f"{session_id}.jsonl")
    with open(file_path, 'w', encoding='utf-8') as f:
        for entry in history:
            f.write(json.dumps(entry) + '\n')

def load_todo_list(session_id: str) -> List[Dict[str, Any]]:
    """
    Loads the todo list from a JSON file in the workspace directory.
    """
    file_path = get_workspace_path(f"{session_id}_todos.json")
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_todo_list(session_id: str, todo_list: List[Dict[str, Any]]):
    """
    Saves the todo list to a JSON file in the workspace directory.
    """
    file_path = get_workspace_path(f"{session_id}_todos.json")
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(todo_list, f, indent=2)

def clear_session_history(session_id: str):
    """
    Clears the conversational session history by deleting the corresponding JSONL file.
    """
    file_path = get_workspace_path(f"{session_id}.jsonl")
    if os.path.exists(file_path):
        os.remove(file_path)

