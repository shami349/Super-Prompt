"""
FastAPI application exposing Super Prompt as a REST API.

The API provides a single endpoint `/run/{prompt_id}` that accepts a JSON body
with variables to render into the prompt template and returns the generated
response from the language model.
"""

import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .runtime import PromptRegistry
from .llm_client import LLMClient


class RunRequest(BaseModel):
    """Schema for request body passed to /run/{prompt_id}."""

    variables: dict


class RunResponse(BaseModel):
    """Schema for response from /run/{prompt_id}."""

    result: str


app = FastAPI(title="Super Prompt API", version="0.1.0")

# Determine path to prompts YAML via environment variable or default
PROMPTS_PATH = os.getenv("PROMPTS_PATH", "prompts/prompts.yaml")


def llm_client_factory(model_name: str) -> LLMClient:
    """
    Factory function to create an LLMClient.

    This can be extended to select different client implementations
    based on the model name.
    """
    return LLMClient(model_name=model_name)


# Create registry and load prompts
registry = PromptRegistry(llm_client_factory)
try:
    registry.load_from_yaml(PROMPTS_PATH)
except FileNotFoundError:
    # It's OK if prompts file doesn't exist at startup; it can be created later
    pass


@app.get("/health")
async def health() -> dict:
    """Simple health check endpoint."""
    return {"status": "ok"}


@app.post("/run/{prompt_id}", response_model=RunResponse)
async def run_prompt(prompt_id: str, body: RunRequest) -> RunResponse:
    """
    Run a prompt by ID with the provided variables.

    Returns the result as a plain string.  If the prompt ID is not found or
    an unexpected error occurs, an HTTPException is raised.
    """
    try:
        result = await registry.run(prompt_id, body.variables)
    except KeyError:
        raise HTTPException(status_code=404, detail="Prompt not found")
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Error while running prompt: {exc}")
    return RunResponse(result=result)