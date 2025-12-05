# Gemini CLI (Python)

This project is a Python-based implementation of the Gemini CLI, migrated from the original JavaScript version.

## Project Structure

- `cli/`: Contains the user-facing CLI, including argument parsing and user interaction logic.
- `core/`: The backend engine that interacts with the Gemini API, manages state, and orchestrates tools.
- `tools/`: A collection of Python modules for various functionalities like file system operations and web fetching.

## Features

The Gemini CLI provides a powerful and flexible interface for interacting with the Gemini API and managing your development workflows. Key features include:

*   **Gemini API Interaction:** Directly communicate with the Gemini API for content generation, chat, and other AI-powered tasks.
*   **Tool Orchestration:** Utilize a suite of built-in tools (file system operations, web fetching, shell command execution) to extend the capabilities of the AI.
*   **Chat History Management:** Maintain a persistent chat history to preserve context across sessions.
*   **State Management:** Track and manage session-specific state variables.
*   **Procedure Execution:** Automate complex sequences of operations by defining and running reusable procedures from JSON files.
*   **Procedure Creation:** Create new procedures through a conversational flow with the AI, defining sequential tool calls for automation.

*   **Agent-to-Agent (A2A) Communication:** (Conceptual, with basic server implementation) Future support for agents to communicate and collaborate.

## Usage

The Gemini CLI operates in an interactive mode, allowing you to converse with the AI and execute commands.

**Starting the CLI:**

To start the interactive CLI, navigate to the project root and run:

```bash
python -m cli.main
```

**Interactive Commands:**

Once in the interactive mode, you can type your prompts or use special commands:

*   **`exit` or `quit`**: Exit the CLI.
*   **`history`**: Display the full chat history.
*   **`state`**: Display the current session state.
*   **`tool_code <tool_name>`**: Display the source code for a specified tool.
*   **`run_procedure <procedure_file_path>`**: Start executing a procedure defined in a JSON file.
*   **`stop_procedure`**: Stop the currently running procedure.

**Example Interaction:**

```
You: Can you help me find information about the latest Python features?
AI: [Model response with information]
You: run_shell_command("ls -l")
AI: [Output of ls -l]
```

## Configuration

To use the Gemini CLI, you need to set your Gemini API key as an environment variable named `GEMINI_API_KEY`.

**Linux/macOS:**
```bash
export GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

**Windows (Command Prompt):**
```bash
set GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

Replace `"YOUR_API_KEY_HERE"` with your actual Gemini API key.

