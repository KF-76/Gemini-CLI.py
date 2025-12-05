import json
import os
from typing import Dict, Any, List

def create_procedure(procedure_name: str, tool_calls_json: str) -> Dict[str, Any]:
    """
    Creates a new JSON procedure file in the 'analysis' directory.

    Args:
        procedure_name: The name of the procedure file (without extension).
        tool_calls_json: A JSON string representing a list of tool call dictionaries.
                         Each dictionary must have "tool_name" and "args" keys.

    Returns:
        A dictionary indicating success or failure.
    """
    analysis_dir = os.path.join(os.path.dirname(__file__), '..', 'analysis')
    file_name = f"{procedure_name}.json"
    file_path = os.path.join(analysis_dir, file_name)

    try:
        tool_calls = json.loads(tool_calls_json)
        if not isinstance(tool_calls, list):
            return {"error": "tool_calls_json must be a JSON array of tool call dictionaries."}
        
        for i, call in enumerate(tool_calls):
            if not isinstance(call, dict) or "tool_name" not in call or "args" not in call:
                return {"error": f"Invalid tool call dictionary at index {i}: {call}. Must have 'tool_name' and 'args'."}

        # Ensure the analysis directory exists
        os.makedirs(analysis_dir, exist_ok=True)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(tool_calls, f, indent=2)
        
        return {"success": True, "message": f"Procedure '{file_name}' created successfully."}

    except json.JSONDecodeError as e:
        return {"error": f"Invalid JSON string provided for tool_calls_json: {e}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred: {e}"}
