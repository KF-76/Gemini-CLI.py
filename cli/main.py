import argparse
import sys
from rich.console import Console
from .config import load_config
from core.main_processor import MainProcessor
from core.state_manager import clear_session_history # New import

from prompt_toolkit import PromptSession
from prompt_toolkit.history import InMemoryHistory

console = Console()

def create_parser():
    """Creates and configures the argument parser."""
    parser = argparse.ArgumentParser(description="Gemini CLI - A Python-based CLI for Google's Gemini models.")
    
    # Example argument
    parser.add_argument(
        "prompt",
        nargs="?",
        default=None,
        help="The prompt to send to the model. If not provided, the CLI will start in interactive mode.",
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 0.1.0"
    )
    
    parser.add_argument(
        "--warn",
        action="store_true",
        help="Show warnings from the Gemini API."
    )

    return parser

def run():
    """The main entry point for the Gemini CLI application."""
    config = load_config() # Load configuration
    parser = create_parser()
    args = parser.parse_args()

    # Pass the --warn flag status into the config
    config['show_warnings'] = args.warn

    main_processor = MainProcessor(config)

    if args.prompt:
        console.print(f"Executing with prompt: [bold cyan]{args.prompt}[/bold cyan]")
        response = main_processor.process_request(args.prompt)
        console.print(response)
    else:
        session = PromptSession(history=InMemoryHistory())
        console.print(f"[bold green]Starting interactive mode... (Type 'exit' to quit)[/bold green]") # Initial welcome message
        while True:
            try:
                user_input = session.prompt(config['interactive_mode_prompt'].replace('[bold green]', '').replace('[/bold green]', '')) # Stripping rich tags
                if user_input.lower() == 'exit':
                    clear_session_history(main_processor.session_id) # Clear session history on exit
                    console.print("[bold yellow]Exiting interactive mode.[/bold yellow]")
                    break
                response = main_processor.process_request(user_input)
                console.print(response)
            except KeyboardInterrupt:
                console.print("\n[bold yellow]Exiting interactive mode.[/bold yellow]")
                break

if __name__ == "__main__":
    run()
