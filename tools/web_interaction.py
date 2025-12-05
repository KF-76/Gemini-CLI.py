import requests
import os
from google import genai
from core.gemini_client import get_gemini_client, generate_content # Assuming core is accessible via sys.path
from typing import Dict, Any, Optional

def web_fetch(url: str) -> Dict[str, Any]:
    """
    Fetches content from a given URL.
    """
    try:
        response = requests.get(url, timeout=10) # 10-second timeout
        response.raise_for_status() # Raise HTTPError for bad responses (4xx or 5xx)
        return {"success": True, "url": url, "content": response.text, "status_code": response.status_code}
    except requests.exceptions.HTTPError as http_err:
        return {"success": False, "url": url, "error": f"HTTP error occurred: {http_err}", "status_code": http_err.response.status_code if http_err.response else None}
    except requests.exceptions.ConnectionError as conn_err:
        return {"success": False, "url": url, "error": f"Connection error occurred: {conn_err}"}
    except requests.exceptions.Timeout as timeout_err:
        return {"success": False, "url": url, "error": f"Timeout error occurred: {timeout_err}"}
    except requests.exceptions.RequestException as req_err:
        return {"success": False, "url": url, "error": f"An unexpected error occurred: {req_err}"}

def google_web_search(query: str) -> Dict[str, Any]:
    """
    Performs a Google web search for the given query using the Gemini API's built-in tool.
    Processes the response to extract text content and citations.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"success": False, "error": "GEMINI_API_KEY not set for web search."}

    client = get_gemini_client(api_key)
    if not client:
        return {"success": False, "error": "Failed to initialize Gemini client for web search."}

    try:
        # Call Gemini API with the googleSearch tool enabled
        response = generate_content(
            client=client,
            model_name='gemini-2.5-flash', # Or a specific 'web-search' model if configured
            contents=[query],
            tools=[{'googleSearch': {}}]
        )

        if response.text:
            search_result_text = response.text
            # Process groundingMetadata for citations if available
            citations = []
            if response.candidates and response.candidates[0].citation_metadata:
                for citation in response.candidates[0].citation_metadata.citations:
                    citations.append({
                        "start_index": citation.start_index,
                        "end_index": citation.end_index,
                        "uri": citation.uri,
                        "title": citation.title
                    })
            
            return {"success": True, "query": query, "result": search_result_text, "citations": citations}
        else:
            return {"success": True, "query": query, "result": "", "message": "No search results found or Gemini model returned empty response."}

    except Exception as e:
        return {"success": False, "query": query, "error": f"Error during web search with Gemini API: {e}"}


