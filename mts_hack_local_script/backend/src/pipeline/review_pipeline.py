from dataclasses import dataclass
from typing import List, Dict, Optional
import logging
import time
import uuid

from .build_pipeline import _create_parsing_request

logger = logging.getLogger(__name__)


@dataclass
class ReviewRequest:
    """Request to review code"""
    session_id: str
    code: str
    original_prompt: str
    project_path: str


@dataclass
class ReviewResult:
    """Review report"""
    review_id: str
    overall_score: int
    levels: Optional[Dict] = None
    critical_issues: Optional[List[str]] = None
    can_proceed: bool = True
    execution_time_ms: int = 0
    error: Optional[str] = None


class ReviewPipeline:
    """5-level code review"""

    REVIEW_LEVELS = [
        'security',
        'dependencies',
        'bugs',
        'types',
        'completeness'
    ]

    def __init__(self, config):
        from ..llm import OllamaClient, PromptFormatter, ResponseParser
        from ..validators import SecurityChecker

        self.config = config
        self.ollama_client = OllamaClient(config)
        self.prompt_formatter = PromptFormatter(config)
        self.response_parser = ResponseParser()
        self.security_checker = SecurityChecker()

    def execute(self, request: ReviewRequest) -> ReviewResult:
        """Execute 5-level REVIEW pipeline"""
        review_id = str(uuid.uuid4())
        start_time = time.time()
        level_results = {}
        total_score = 0

        try:
            levels_map = {
                'security': 'review_security.txt',
                'dependencies': 'review_dependencies.txt',
                'bugs': 'review_logic.txt',
                'types': 'review_types.txt',
                'completeness': 'review_completeness.txt'
            }

            for level_name in self.REVIEW_LEVELS:
                prompt_file = levels_map.get(level_name, 'review_security.txt')

                context_data = {
                    'code': request.code,
                    'original_prompt': request.original_prompt,
                    'level': level_name
                }

                review_req = self.prompt_formatter.create_request(
                    system_prompt_name=prompt_file,
                    user_input=f"Review this code:\n{request.code}",
                    context_data=context_data
                )

                assembled = self.prompt_formatter.format_prompt(review_req)

                llm_req = self.ollama_client.create_request(
                    system_prompt=assembled.system_prompt,
                    user_prompt=assembled.user_prompt,
                    temperature=0.1,
                    top_p=self.config.LLM_TOP_P,
                    top_k=self.config.LLM_TOP_K,
                    num_predict=256,
                    num_ctx=4096
                )

                llm_response = self.ollama_client.generate(llm_req)

                parsed = self.response_parser.parse(
                    _create_parsing_request(llm_response.text, 'json')
                )

                level_result = {
                    'score': parsed.content.get('score', 50) if parsed.valid and isinstance(parsed.content, dict) else 50,
                    'issues': parsed.content.get('issues', []) if parsed.valid and isinstance(parsed.content, dict) else [],
                    'passed': parsed.content.get('passed', True) if parsed.valid and isinstance(parsed.content, dict) else True
                }

                level_results[level_name] = level_result
                total_score += level_result['score']

            overall_score = total_score // len(self.REVIEW_LEVELS)

            critical_issues = []
            security_result = level_results.get('security', {})
            if not security_result.get('passed', True):
                critical_issues.extend(security_result.get('issues', []))

            bugs_result = level_results.get('bugs', {})
            critical_issues.extend(bugs_result.get('issues', []))

            can_proceed = (
                security_result.get('passed', True) and
                overall_score >= 70
            )

            execution_time = int((time.time() - start_time) * 1000)

            return ReviewResult(
                review_id=review_id,
                overall_score=overall_score,
                levels=level_results,
                critical_issues=critical_issues,
                can_proceed=can_proceed,
                execution_time_ms=execution_time
            )

        except Exception as e:
            logger.error(f"Review pipeline error: {e}", exc_info=True)
            return ReviewResult(
                review_id=review_id,
                overall_score=0,
                error=str(e)
            )

    def validate_input(self, request: ReviewRequest) -> bool:
        """Validate ReviewRequest"""
        return bool(request.code and request.original_prompt)

    def format_output(self, result: ReviewResult) -> Dict:
        """Format for API response"""
        return {
            'review_id': result.review_id,
            'overall_score': result.overall_score,
            'levels': result.levels,
            'critical_issues': result.critical_issues,
            'can_proceed': result.can_proceed,
            'execution_time_ms': result.execution_time_ms,
            'error': result.error
        }

    def _stream_status(self, session_id: str, phase: str):
        """Stream status to client"""
        logger.info(f"ReviewPipeline [{session_id}]: {phase}")