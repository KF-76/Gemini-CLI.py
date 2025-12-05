from typing import Dict, Callable, Any

from tools.file_system import list_directory, read_file, write_file, replace
from tools.shell_commands import run_shell_command
from tools.web_interaction import web_fetch, google_web_search
from tools.state_and_task import save_memory, write_todos
from tools.procedure_runner import run_procedure
from tools.procedure_creator import create_procedure
from core.task_persistence import upload_workspace_to_gcs, download_workspace_from_gcs # New import

class ToolRegistry:
    """
    Manages the registration and lookup of available tools.
    """
    def __init__(self):
        self._tools: Dict[str, Callable] = {}

    def register_tool(self, name: str, func: Callable):
        """Registers a callable function as a tool."""
        if not callable(func):
            raise ValueError(f"Tool '{name}' must be a callable function.")
        self._tools[name] = func

    def get_tool(self, name: str) -> Callable:
        """Retrieves a registered tool by its name."""
        if name not in self._tools:
            raise KeyError(f"Tool '{name}' not found in registry.")
        return self._tools[name]

    def list_tools(self) -> Dict[str, Callable]:
        """Lists all registered tools."""
        return self._tools

def execute_tool(tool_name: str, args: Dict[str, Any], tool_registry: ToolRegistry) -> Dict[str, Any]:
    """
    Executes a registered tool with the given arguments, ensuring the result is always a dictionary.
    """
    try:
        tool_func = tool_registry.get_tool(tool_name)
        
        result = tool_func(**args)
        if not isinstance(result, dict):
            # Wrap non-dictionary results in a dictionary under an 'output' key
            return {"output": result}
        return result
    except KeyError:
        return {"error": f"Tool '{tool_name}' not found."}
    except TypeError as e:
        return {"error": f"Error executing tool '{tool_name}': Invalid arguments. {e}"}
    except Exception as e:
        return {"error": f"An unexpected error occurred while executing tool '{tool_name}': {e}"}

# Example tool (will be moved to tools ecosystem later)
def example_tool(param1: str, param2: int) -> Dict[str, Any]:
    """An example tool that returns its parameters."""
    return {"result": f"Example tool executed with param1='{param1}' and param2={param2}"}

# Initialize a global tool registry (or manage it through dependency injection)
# For now, a global instance for simplicity
tool_registry = ToolRegistry()
tool_registry.register_tool("example_tool", example_tool)

# Register file system tools
tool_registry.register_tool("list_directory", list_directory)
tool_registry.register_tool("read_file", read_file)
tool_registry.register_tool("write_file", write_file)
tool_registry.register_tool("replace", replace)

# Register shell execution tools
tool_registry.register_tool("run_shell_command", run_shell_command)

# Register web interaction tools
tool_registry.register_tool("web_fetch", web_fetch)
tool_registry.register_tool("google_web_search", google_web_search)

# Register state and task management tools
tool_registry.register_tool("save_memory", save_memory)
tool_registry.register_tool("write_todos", write_todos)
tool_registry.register_tool("run_procedure", lambda procedure_file: run_procedure(procedure_file=procedure_file, execute_tool_func=execute_tool, tool_registry=tool_registry))
tool_registry.register_tool("create_procedure", create_procedure)

# Register task persistence tools
tool_registry.register_tool("upload_workspace_to_gcs", upload_workspace_to_gcs)
tool_registry.register_tool("download_workspace_from_gcs", download_workspace_from_gcs)
