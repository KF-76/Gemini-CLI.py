import json
import os
from typing import List, Dict, Any

# Define a memory file in the workspace
MEMORY_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "workspace", "memory.json")
TODO_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "workspace", "todos.json")

def _ensure_workspace_exists():
    """Ensures the workspace directory exists."""
    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)

def save_memory(fact: str) -> Dict[str, Any]:
    """
    Saves a specific piece of information or fact to your long-term memory.
    Appends the new fact to a JSON file.
    """
    _ensure_workspace_exists()
    memory = []
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, 'r', encoding='utf-8') as f:
                memory = json.load(f)
        except json.JSONDecodeError:
            # Handle empty or malformed JSON file
            memory = []
    
    memory.append(fact)
    
    try:
        with open(MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(memory, f, indent=2)
        return {"success": True, "message": f"Fact saved to memory: {fact}"}
    except Exception as e:
        return {"success": False, "message": f"Error saving memory: {e}"}

def write_todos(todos: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Writes a list of todo items to a file, replacing existing content.
    """
    _ensure_workspace_exists()
    try:
        with open(TODO_FILE, 'w', encoding='utf-8') as f:
            json.dump(todos, f, indent=2)
        return {"success": True, "message": f"Successfully wrote {len(todos)} todo items to {TODO_FILE}"}
    except Exception as e:
        return {"success": False, "message": f"Error writing todos: {e}"}
