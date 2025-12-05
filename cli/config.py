import os
from dotenv import load_dotenv

def get_default_config():
    """
    Returns the default configuration settings for the CLI.
    """
    config = {
        "gemini_api_key": os.getenv("GEMINI_API_KEY"),
        "model_name": "gemini-2.5-flash",
        "interactive_mode_prompt": "[bold green]Gemini >[/bold green] ",
        "system_instruction": "You are a helpful AI assistant.",
        "log_level": "INFO",
    }
    return config

def load_config():
    """
    Loads configuration from various sources, respecting precedence:
    workspace settings > user settings > system-wide defaults.
    Also loads environment variables from .env files.
    """
    load_dotenv() # Load .env file variables

    # Start with default configuration
    config = get_default_config()

    # TODO: Implement loading from user and workspace specific configuration files
    # For now, environment variables and defaults are the only sources.

    return config

