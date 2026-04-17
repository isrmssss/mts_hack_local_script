from dataclasses import dataclass, field
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class SimpleTokenCounter:
    def count(self, text: str) -> int:
        if not text:
            return 0
        return len(text) // 4 + 1


@dataclass
class ContextRequest:
    plan: Optional[Dict] = None
    project_context: str = ""
    rag_results: Optional[List[str]] = None
    previous_messages: Optional[List[Dict]] = None
    additional_context: str = ""
    reserved_tokens: int = 800


@dataclass
class FormattedContext:
    formatted_text: str
    token_count: int
    compression_applied: bool
    compressed_from: int = 0
    warnings: List[str] = field(default_factory=list)
    sections_included: Dict = field(default_factory=dict)


class ContextManager:
    def __init__(self, config):
        self.max_context = getattr(config, 'OLLAMA_NUM_CTX', 4096)
        self.token_counter = SimpleTokenCounter()

    def format_context(self, request: ContextRequest) -> FormattedContext:
        warnings = []
        sections_included = {}

        plan_tokens = self.token_counter.count(str(request.plan)) if request.plan else 0
        project_tokens = self.token_counter.count(request.project_context)
        rag_tokens = sum(self.token_counter.count(r) for r in (request.rag_results or []))
        msg_tokens = sum(self.token_counter.count(str(m)) for m in (request.previous_messages or []))
        additional_tokens = self.token_counter.count(request.additional_context)

        total_tokens = plan_tokens + project_tokens + rag_tokens + msg_tokens + additional_tokens
        available_tokens = self.max_context - request.reserved_tokens
        original_count = total_tokens

        if total_tokens > available_tokens:
            logger.warning(f"Context compression needed: {total_tokens} > {available_tokens}")

            if request.previous_messages and len(request.previous_messages) > 3:
                removed_count = len(request.previous_messages) - 3
                request.previous_messages = request.previous_messages[-3:]
                msg_tokens = sum(self.token_counter.count(str(m)) for m in request.previous_messages)
                warnings.append(f"Removed {removed_count} old messages")

            if request.rag_results and len(request.rag_results) > 2:
                request.rag_results = request.rag_results[:2]
                rag_tokens = sum(self.token_counter.count(r) for r in request.rag_results)
                warnings.append("Reduced RAG results from 3 to 2")

            if project_tokens > 1000:
                request.project_context = request.project_context[:4000]
                project_tokens = self.token_counter.count(request.project_context)
                warnings.append("Truncated project context")

            total_tokens = (
                self.token_counter.count(str(request.plan) or "") +
                project_tokens +
                rag_tokens +
                msg_tokens +
                additional_tokens
            )

            if total_tokens > available_tokens:
                logger.error(f"CRITICAL: Still over budget: {total_tokens}")
                warnings.append("CRITICAL: Still over token budget after compression")

        sections = []

        if request.plan:
            sections.append(f"## Plan\n{str(request.plan)}")
            sections_included['plan'] = True

        if request.project_context:
            sections.append(f"## Project Context\n{request.project_context}")
            sections_included['project_context'] = True

        if request.rag_results:
            rag_text = "\n\n".join(f"- {r}" for r in request.rag_results)
            sections.append(f"## Similar Examples (RAG)\n{rag_text}")
            sections_included['rag_results'] = len(request.rag_results)

        if request.previous_messages:
            msg_text = "\n".join(str(m) for m in request.previous_messages)
            sections.append(f"## Previous Messages\n{msg_text}")
            sections_included['messages'] = len(request.previous_messages)

        if request.additional_context:
            sections.append(f"## Additional\n{request.additional_context}")
            sections_included['additional'] = True

        formatted_text = "\n\n".join(sections)

        return FormattedContext(
            formatted_text=formatted_text,
            token_count=self.token_counter.count(formatted_text),
            compression_applied=(total_tokens != original_count),
            compressed_from=original_count,
            warnings=warnings,
            sections_included=sections_included
        )