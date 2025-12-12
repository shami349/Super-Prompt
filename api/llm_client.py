"""
Abstract client for a language model provider.

This class can be extended or replaced to integrate with
a concrete API such as OpenAI, Azure, or any other provider.
It exposes a single method `chat` that accepts a list of
Message objects and returns the assistant's response as a string.
"""

from typing import List
from .models import Message, LLMConfig


class LLMClient:
    """
    Thin wrapper around a language model provider.

    To integrate with a real LLM, subclass this class and override
    the `chat` method to call the provider's chat API using
    the provided messages and configuration parameters.
    """

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name

    async def chat(self, messages: List[Message], config: LLMConfig) -> str:
        """
        Send a list of chat messages to the language model and return its response.

        Parameters
        ----------
        messages: List[Message]
            Conversation messages in order.
        config: LLMConfig
            Parameters controlling sampling and output length.

        Returns
        -------
        str
            The content of the assistant's response.
        """
        raise NotImplementedError(
            "LLMClient.chat must be implemented to call a real provider"
        )