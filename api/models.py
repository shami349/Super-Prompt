"""
Common data structures used by the Super Prompt runtime and API.

Defines roles, configuration parameters for language model calls,
and a prompt definition that encapsulates all metadata needed
to construct and run prompts.
"""

from dataclasses import dataclass
from typing import Dict, Any, Literal, Optional

# Role type for chat messages.
Role = Literal["system", "user", "assistant"]


@dataclass
class Message:
    """Represents a single message in a chat conversation."""

    role: Role
    content: str


@dataclass
class LLMConfig:
    """Configuration parameters for invoking a language model."""

    temperature: float = 0.2
    top_p: float = 0.95
    top_k: int = 40
    max_tokens: int = 512


@dataclass
class PromptDef:
    """
    Metadata and templates that define a prompt.

    Attributes
    ----------
    id: Unique identifier for the prompt definition.
    type: A high-level type descriptor (classification, extraction, reasoning, etc.).
    strategy: Strategy for prompting (zero_shot, few_shot, cot, self_consistency, react).
    model: Name of the underlying LLM to use.
    config: Optional configuration overrides for the LLM.
    system: Optional system-level instruction inserted at the start of the conversation.
    user_template: Jinja2 template string for the user message, with placeholders for variables.
    few_shot_examples: Optional assistant message containing few-shot examples or context.
    """

    id: str
    type: str
    strategy: str
    model: str
    config: Dict[str, Any]
    user_template: str
    system: Optional[str] = None
    few_shot_examples: Optional[str] = None