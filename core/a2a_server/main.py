from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
from typing import Dict, Any

# Import MainProcessor and load_config from the CLI package
# Assuming the A2A server runs in the same Python environment
from cli.config import load_config
from core.main_processor import MainProcessor

# Initialize MainProcessor globally
config = load_config()
main_processor_instance = MainProcessor(config)

class TaskRequest(BaseModel):
    """
    Represents an incoming task request for the A2A server.
    """
    task_id: str
    command: str
    args: Dict[str, Any] = {}
    context: Dict[str, Any] = {}

app = FastAPI(
    title="Gemini CLI A2A Server",
    description="Server for Agent-to-Agent (A2A) communication and IDE integration.",
    version="0.1.0"
)

@app.get("/")
async def read_root():
    return {"message": "Gemini CLI A2A Server is running!"}

@app.post("/task")
async def receive_task(task_request: TaskRequest):
    """
    Receives a task request from an A2A client or IDE plugin and processes it.
    """
    print(f"Received task: {task_request.task_id} - {task_request.command}") # For demonstration

    # Process the command using the MainProcessor
    # For A2A, we need to adapt the MainProcessor to handle structured requests
    # and return structured responses.
    # For simplicity, we'll map 'command' to user_prompt for now.
    response_from_processor = main_processor_instance.process_request(task_request.command)
    
    # In a real A2A system, this would involve more sophisticated task management
    # and potentially asynchronous handling.
    return {
        "task_id": task_request.task_id,
        "status": "processed", # Placeholder status
        "result": response_from_processor,
        "message": f"Task '{task_request.task_id}' processed."
    }

# Example of how to run this server using uvicorn:
# uvicorn core.a2a_server.main:app --host 0.0.0.0 --port 8001
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
