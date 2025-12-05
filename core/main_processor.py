import uuid
from typing import List, Dict, Any, Optional

from rich.console import Console
import json
import contextlib
import io

from google.genai import types
from core.gemini_client import get_gemini_client, generate_content
from core.tool_orchestrator import ToolRegistry, execute_tool, tool_registry
from core.state_manager import load_session_history, save_session_history, DEFAULT_WORKSPACE_DIR # noqa: E501
from tools.procedure_runner import run_procedure

console = Console()

class MainProcessor:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.api_key = config.get("gemini_api_key")
        self.model_name = config.get("model_name", "gemini-2.5-flash")
        self.system_instruction = config.get("system_instruction", "You are a helpful AI assistant.") + \
                                  " When the user asks to 'run a procedure' or 'try a procedure', your task is to call the `run_procedure` tool with the procedure file name, including the '.json' extension." + \
                                  " When the user asks to 'create a procedure', engage in a conversational flow to gather the necessary tool calls. For each tool call, ask the user for the `tool_name` and then for the arguments (e.g., `file_path`, `content`). Once all tool calls are defined, call the `create_procedure` tool with the collected information."
        self.show_warnings = config.get("show_warnings", False)
        self.gemini_client = self._initialize_gemini_client()
        self.tool_registry = tool_registry
        self.tool_registry.register_tool("run_procedure", lambda procedure_file: run_procedure(procedure_file=procedure_file, execute_tool_func=execute_tool, tool_registry=tool_registry))
        self.session_id = self._get_or_create_session_id()

        self.procedure_queue: Optional[List[Dict[str, Any]]] = None
        self.procedure_current_turn: int = 0
        self.procedure_current_step: int = 0

    def _format_tool_result(self, tool_name: str, tool_result: Dict[str, Any]) -> str:
        """
        Formats the tool result for human readability based on the tool name.
        """
        if not isinstance(tool_result, dict):
            return f"[bold red]Tool '{tool_name}' returned a non-dictionary result:[/bold red] {tool_result}"
        
        if tool_result.get("error"):
            return f"[bold red]Error:[/bold red] {tool_result['error']}"
        
        if tool_name == "list_directory":
            files = tool_result.get("files", [])
            if files:
                return "Files in directory:\n" + "\n".join(f"- {f}" for f in files)
            return "No files found in directory."
        elif tool_name == "read_file":
            content = tool_result.get("content", "")
            if content:
                return f"File Content:\n[dim]{content}[/dim]"
            return "File is empty or could not be read."
        elif tool_name == "run_shell_command":
            stdout = tool_result.get("stdout", "").strip()
            stderr = tool_result.get("stderr", "").strip()
            returncode = tool_result.get("returncode", 0)
            
            output = f"[bold white]Command:[/bold white] {tool_result.get('command')}\n"
            output += f"[bold white]Return Code:[/bold white] {returncode}\n"
            if stdout:
                output += f"[bold white]STDOUT:[/bold white]\n[dim]{stdout}[/dim]\n"
            if stderr:
                output += f"[bold red]STDERR:[/bold red]\n[dim]{stderr}[/dim]\n"
            return output
        elif tool_name == "google_web_search":
            search_result = tool_result.get("result", "")
            citations = tool_result.get("citations", [])
            output = f"[bold white]Search Results:[/bold white]\n{search_result}\n"
            if citations:
                output += "[bold white]Citations:[/bold white]\n"
                for i, citation in enumerate(citations):
                    output += f"- [{i+1}] {citation.get('title', 'No Title')} ({citation.get('uri', 'No URI')})\n"
            return output
        elif tool_name == "save_memory":
            return tool_result.get("message", "Memory saved.")
        elif tool_name == "write_todos":
            return tool_result.get("message", "Todos written.")
        elif tool_name == "run_procedure":
            return tool_result.get("execution_log", "Procedure execution finished.")
        # Generic fallback for other tools
        return f"Tool Output:\n[dim]{json.dumps(tool_result, indent=2)}[/dim]"

    def _initialize_gemini_client(self):
        """Initializes the Gemini client."""
        client = get_gemini_client(self.api_key)
        if not client:
            console.print("[bold red]ERROR: Gemini client could not be initialized. Please check your API key.[/bold red]")
        return client

    def _get_or_create_session_id(self) -> str:
        """Gets the current session ID or creates a new one."""
        session_id = "default_cli_session"
        self.system_instruction += f" The current session ID is '{session_id}'."
        return session_id

    def _should_confirm_tool_execution(self, tool_name: str) -> bool:
        """Determines if user confirmation is needed for a tool."""
        # During procedure execution, do not ask for confirmation
        if self.procedure_queue is not None:
            return False
        # For now, all tools require confirmation.
        return True

    def process_request(self, user_prompt: str) -> str:
        """
        Processes a user request, interacting with the Gemini API and handling tool calls in a loop.
        """
        if not self.gemini_client:
            return "[bold red]Cannot process request: Gemini client not initialized.[/bold red]"

        history = load_session_history(self.session_id)
        history.append({"role": "user", "parts": [user_prompt]})

        while True: # Start of the main loop
            contents = []
            for entry in history:
                parts = []
                for item in entry["parts"]:
                    if isinstance(item, str):
                        parts.append(types.Part.from_text(text=item))
                    elif isinstance(item, dict):
                        if "function_call" in item:
                            parts.append(types.Part(function_call=types.FunctionCall(**item["function_call"])))
                        elif "function_response" in item:
                            parts.append(types.Part.from_function_response(name=item["function_response"]["name"], response=item["function_response"]["response"]))
                        else:
                            parts.append(types.Part.from_text(text=str(item)))
                    else:
                        parts.append(types.Part.from_text(text=str(item)))
                contents.append(types.Content(role=entry["role"], parts=parts))

            available_tools_for_api = []
            for name, tool_func in self.tool_registry.list_tools().items():
                parameters = {}
                if name == "list_directory":
                    parameters = { "type": "object", "properties": { "dir_path": {"type": "string"} }, "required": ["dir_path"] }
                elif name == "read_file":
                    parameters = { "type": "object", "properties": { "file_path": {"type": "string"} }, "required": ["file_path"] }
                elif name == "replace":
                    parameters = { "type": "object", "properties": { "file_path": {"type": "string"}, "old_string": {"type": "string"}, "new_string": {"type": "string"} }, "required": ["file_path", "old_string", "new_string"] }
                elif name == "run_procedure":
                    parameters = { "type": "object", "properties": { "procedure_file": {"type": "string", "description": "The name of the JSON file in the 'analysis' folder."} }, "required": ["procedure_file"] }
                elif name == "create_procedure":
                    parameters = { "type": "object", "properties": { "procedure_name": {"type": "string", "description": "The name of the procedure file (without extension)."}, "tool_calls_json": {"type": "string", "description": "A JSON string representing a list of tool call dictionaries."} }, "required": ["procedure_name", "tool_calls_json"] }
                
                available_tools_for_api.append(
                    {"function_declarations": [
                        {"name": name, "description": tool_func.__doc__ or "A helpful tool.", "parameters": parameters}
                    ]}
                )
            try:
                console.print("[yellow]Calling Gemini API...[/yellow]")
                api_response = generate_content(
                    client=self.gemini_client,
                    model_name=self.model_name,
                    contents=contents,
                    system_instruction=self.system_instruction,
                    tools=available_tools_for_api
                )

                if not api_response.candidates:
                    return "[bold red]No response from API.[/bold red]"

                candidate_part = api_response.candidates[0].content.parts[0]

                if hasattr(candidate_part, 'text') and candidate_part.text:
                    final_response_text = candidate_part.text
                    history.append({"role": "model", "parts": [final_response_text]})
                    save_session_history(self.session_id, history)
                    return final_response_text

                elif hasattr(candidate_part, 'function_call') and candidate_part.function_call:
                    tool_call = candidate_part.function_call
                    tool_name = tool_call.name
                    tool_args = dict(tool_call.args)

                    console.print(f"[bold magenta]Model requested tool:[/bold magenta] {tool_name} with args {tool_args}")

                    if self._should_confirm_tool_execution(tool_name):
                        confirmation = console.input(
                            f"[yellow]Model wants to execute tool '{tool_name}' with args {tool_args}. Confirm? (y/N): "
                        ).lower()
                        if confirmation != 'y':
                            return "[yellow]Tool execution cancelled by user.[/yellow]"

                    tool_result = execute_tool(tool_name, tool_args, self.tool_registry)
                    console.print(f"[bold magenta]Tool '{tool_name}' executed.[/bold magenta]\n{self._format_tool_result(tool_name, tool_result)}")

                    history.append({"role": "model", "parts": [{"function_call": {"name": tool_call.name, "args": tool_call.args}}]})
                    history.append({"role": "tool", "parts": [{"function_response": {"name": tool_name, "response": tool_result}}]})
                    
                    # Loop continues, will call API again with the new history
                    continue

                else:
                    # Fallback for unexpected response structure
                    return "[bold red]API response was not text or a tool call.[/bold red]"

            except Exception as e:
                console.print(f"[bold red]An error occurred during API interaction:[/bold red] {e}")
                return f"[bold red]Error: {e}[/bold red]"