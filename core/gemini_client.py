import os
from google import genai
from google.genai import types
from typing import Optional, List, Dict, Any

def get_gemini_client(api_key: str) -> Optional[genai.Client]:
    """
    Configures and returns a Gemini client using the provided API key.
    """
    if not api_key:
        print("ERROR: API key not provided.") # TODO: Use rich.console for better output
        return None
    
    try:
        client = genai.Client(api_key=api_key)
        return client
    except Exception as e:
        print(f"Error creating Gemini client: {e}") # TODO: Use rich.console for better output
        return None

def generate_content(
    client: genai.Client,
    model_name: str,
    contents: List[Any],
    system_instruction: str = "",
    tools: Optional[List[Dict[str, Any]]] = None,
    temperature: float = 0.5,
    max_output_tokens: Optional[int] = None
) -> Any:
    """
    Generates content using the Gemini model.
    """
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        tools=tools,
        temperature=temperature,
        max_output_tokens=max_output_tokens
    )

    response = client.models.generate_content(
        model=model_name,
        contents=contents,
        config=config
    )
    return response

