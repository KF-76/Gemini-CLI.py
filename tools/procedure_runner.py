import json
import os
from typing import Dict, Any, Callable

def run_procedure(procedure_file: str, execute_tool_func: Callable, tool_registry: Any) -> Dict[str, Any]:
    """
    Reads a JSON procedure file and executes the defined sequence of tool calls.

    Args:
        procedure_file: The name of the JSON file in the 'analysis' folder.
        execute_tool_func: The function to use for executing tools.
        tool_registry: The tool registry instance.

    Returns:
        A dictionary containing a log of the execution.
    """
    analysis_dir = os.path.join(os.path.dirname(__file__), '..', 'analysis')
    file_path = os.path.join(analysis_dir, procedure_file)

    if not os.path.exists(file_path):
        return {"error": f"Procedure file '{procedure_file}' not found in '{analysis_dir}'."}

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            procedure_steps = json.load(f)
    except json.JSONDecodeError as e:
        return {"error": f"Invalid JSON in procedure file '{procedure_file}': {e}"}
    except Exception as e:
        return {"error": f"Error reading procedure file '{procedure_file}': {e}"}

    execution_log = [f"--- Starting Execution of Procedure: {procedure_file} ---"]

    for i, step in enumerate(procedure_steps):
        tool_name = step.get("tool_name")
        tool_args = step.get("args", {})

        if not tool_name:
            execution_log.append(f"Step {i+1}: Skipped - 'tool_name' is missing.")
            continue

        execution_log.append(f"Step {i+1}: Executing tool '{tool_name}' with args {tool_args}")
        
        try:
            result = execute_tool_func(tool_name, tool_args, tool_registry)
            execution_log.append(f"Step {i+1} Output: {json.dumps(result, indent=2)}")
        except Exception as e:
            error_message = f"Step {i+1} Error: An unexpected error occurred while executing tool '{tool_name}': {e}"
            execution_log.append(error_message)
            # Optionally, decide if the procedure should stop on error
            # execution_log.append("--- Halting procedure due to error. ---")
            # return {"execution_log": "\n".join(execution_log)}

    execution_log.append(f"--- Procedure Execution Finished ---")
    
    return {"execution_log": "\n".join(execution_log)}
