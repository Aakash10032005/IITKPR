"""Shared LLM helpers and wrapper utilities.

Uses OpenRouter API for LLM access (OpenAI-compatible API).
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

_client = None
_demo_mode = False

# OpenRouter API base URL
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Use a FREE model on OpenRouter
DEFAULT_MODEL = "meta-llama/llama-3.2-3b-instruct:free"


def is_demo_mode():
    """Check if running in demo mode (no API key)."""
    return _demo_mode or not get_api_key()


def get_api_key():
    """Get OpenRouter API key from environment."""
    return os.getenv("OPENROUTER_API_KEY")


def get_client():
    """Get or create OpenRouter client singleton."""
    global _client, _demo_mode
    
    api_key = get_api_key()
    if not api_key:
        _demo_mode = True
        print("WARNING: No OPENROUTER_API_KEY found. Running in DEMO mode with heuristic scoring.")
        return None
    
    if _client is None:
        from openai import OpenAI
        _client = OpenAI(
            base_url=OPENROUTER_BASE_URL,
            api_key=api_key,
        )
    return _client


def chat_completion(prompt: str, model: str = None, max_tokens: int = 500, temperature: float = 0.1) -> str:
    """
    Make a chat completion request using OpenRouter API.
    
    Uses FREE models by default:
    - meta-llama/llama-3.2-3b-instruct:free (default)
    """
    if model is None:
        model = DEFAULT_MODEL
        
    client = get_client()
    
    if client is None:
        raise ValueError("Demo mode - no LLM available")
    
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=temperature,
        extra_headers={
            "HTTP-Referer": "https://github.com/KDSH2026",
            "X-Title": "KDSH 2026 Track A"
        }
    )
    return response.choices[0].message.content.strip()
