"""
Core runtime for Super Prompt.

This module loads prompt definitions from YAML, renders Jinja2 templates,
and runs them via the LLM client.  It also implements strategies such as
chain-of-thought and self-consistency.
"""

from typing import Dict, Any, Callable, List
import yaml
from jinja2 import Template
from collections import Counter

from .models import PromptDef, Message, LLMConfig
from .llm_client import LLMClient


class PromptRegistry:
    """
    Registry for prompt definitions and runtime executor.

    The registry loads prompt definitions from a YAML file and provides
    a method to run a prompt by its ID with a given set of variables.
    """

    def __init__(self, llm_client_factory: Callable[[str], LLMClient]):
        # Factory to produce an LLMClient given a model name
        self.llm_client_factory = llm_client_factory
        # Map from prompt IDs to definitions
        self.prompts: Dict[str, PromptDef] = {}

    def load_from_yaml(self, path: str) -> None:
        """Load prompt definitions from the given YAML file."""
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        for pid, cfg in data.items():
            self.prompts[pid] = PromptDef(
                id=pid,
                type=cfg.get("type", "generic"),
                strategy=cfg.get("strategy", "zero_shot"),
                model=cfg.get("model", "gpt-5.1"),
                config=cfg.get("config", {}),
                system=cfg.get("system"),
                user_template=cfg.get("user_template", ""),
                few_shot_examples=cfg.get("few_shot_examples"),
            )

    async def _single_run(
        self, prompt_def: PromptDef, variables: Dict[str, Any]
    ) -> str:
        """
        Run a single execution of the prompt without self-consistency.

        This constructs the message list according to the prompt definition,
        renders the user template with provided variables, applies any
        strategy-specific modifications (e.g. chain-of-thought), and calls
        the LLM.
        """
        llm = self.llm_client_factory(prompt_def.model)

        # Render the user message with Jinja2
        tmpl = Template(prompt_def.user_template)
        user_content = tmpl.render(**variables)

        messages: List[Message] = []
        if prompt_def.system:
            messages.append(Message(role="system", content=prompt_def.system))
        if prompt_def.few_shot_examples:
            # Few-shot examples are added as an assistant message to provide examples
            messages.append(
                Message(role="assistant", content=prompt_def.few_shot_examples)
            )

        # Chain-of-thought strategy: encourage the model to show reasoning
        if prompt_def.strategy == "cot":
            user_content = f"{user_content}\nLet's think step by step."

        messages.append(Message(role="user", content=user_content))

        cfg = LLMConfig(
            temperature=prompt_def.config.get("temperature", 0.2),
            top_p=prompt_def.config.get("top_p", 0.95),
            top_k=prompt_def.config.get("top_k", 40),
            max_tokens=prompt_def.config.get("max_tokens", 512),
        )

        return await llm.chat(messages, cfg)

    async def run(self, prompt_id: str, variables: Dict[str, Any]) -> str:
        """
        Execute a prompt by ID with the provided variables.

        Handles strategies like self-consistency by running multiple samples and
        aggregating results.  For unknown strategies or simple strategies,
        falls back to a single run.
        """
        if prompt_id not in self.prompts:
            raise KeyError(f"Prompt '{prompt_id}' not found")

        p = self.prompts[prompt_id]

        # Self-consistency strategy: run multiple samples and return the most
        # common answer (last line of each output)
        if p.strategy == "self_consistency":
            samples = int(p.config.get("samples", 5))
            answers: List[str] = []
            for _ in range(samples):
                raw = await self._single_run(p, variables)
                # Use the last line as the final answer for aggregation
                last_line = raw.strip().splitlines()[-1]
                answers.append(last_line)
            most_common, _count = Counter(answers).most_common(1)[0]
            return most_common

        # Unknown strategy could be added here

        return await self._single_run(p, variables)