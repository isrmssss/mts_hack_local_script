from dataclasses import dataclass, field
from typing import Dict, Optional, List
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class PromptFormattingRequest:
    system_prompt_name: str
    user_input: str
    context_data: Optional[Dict] = None


@dataclass
class AssembledPrompt:
    system_prompt: str
    user_prompt: str
    estimated_tokens: int
    context_chunks: Dict = field(default_factory=dict)


class PromptFormatter:
    def __init__(self, config):
        self.config = config
        self.system_prompts_path = Path("config/system_prompts")
        from .context_manager import ContextManager, ContextRequest
        self.context_manager = ContextManager(config)
        self.token_counter = ContextManager(config).token_counter

    def create_request(
        self,
        system_prompt_name: str,
        user_input: str,
        context_data: Optional[Dict] = None
    ) -> PromptFormattingRequest:
        """Создать запрос для форматирования промпта"""
        return PromptFormattingRequest(
            system_prompt_name=system_prompt_name,
            user_input=user_input,
            context_data=context_data
        )

    def format_prompt(self, request: PromptFormattingRequest) -> AssembledPrompt:
        system_prompt_path = self.system_prompts_path / request.system_prompt_name

        if not system_prompt_path.exists():
            logger.error(f"System prompt not found: {system_prompt_path}")
            system_prompt = ""
        else:
            with open(system_prompt_path, 'r', encoding='utf-8') as f:
                system_prompt = f.read()

        from .context_manager import ContextRequest
        context_request = ContextRequest(
            plan=request.context_data.get('plan') if request.context_data else None,
            project_context=request.context_data.get('local_md', '') if request.context_data else '',
            rag_results=request.context_data.get('rag_results') if request.context_data else None,
            previous_messages=request.context_data.get('previous_messages') if request.context_data else None,
            reserved_tokens=self._estimate_reserved(system_prompt, request.user_input)
        )

        formatted_context = self.context_manager.format_context(context_request)

        user_prompt_parts = [request.user_input]

        if formatted_context.formatted_text:
            user_prompt_parts.append(f"\n\nContext:\n{formatted_context.formatted_text}")

        user_prompt = "\n".join(user_prompt_parts)

        total_tokens = (
            self.token_counter.count(system_prompt) +
            self.token_counter.count(user_prompt)
        )

        if total_tokens > self.config.OLLAMA_NUM_CTX:
            logger.warning(f"Total tokens {total_tokens} exceeds context!")

        return AssembledPrompt(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            estimated_tokens=total_tokens,
            context_chunks=formatted_context.sections_included
        )

    def _estimate_reserved(self, system_prompt: str, user_input: str) -> int:
        return (
            self.token_counter.count(system_prompt) +
            self.token_counter.count(user_input) +
            200
        )