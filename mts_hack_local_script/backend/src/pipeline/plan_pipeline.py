from dataclasses import dataclass
from typing import List, Dict, Optional
import logging
import time
import uuid

logger = logging.getLogger(__name__)


def _create_parsing_request(text: str, fmt: str):
    from ..llm.response_parser import ParsingRequest
    return ParsingRequest(text, fmt)


@dataclass
class PlanRequest:
    """Request to create plan"""
    session_id: str
    prompt: str
    project_path: str
    use_local_md: bool = True
    pipeline_level: str = 'full'


@dataclass
class PlanResult:
    """Generated plan"""
    plan_id: str
    status: str
    plan: Optional[Dict] = None
    clarifications_asked: int = 0
    rag_results_used: int = 0
    execution_time_ms: int = 0
    error: Optional[str] = None


class PlanPipeline:
    """Generate implementation plan"""

    def __init__(self, config):
        from ..llm import OllamaClient, PromptFormatter, ResponseParser
        from ..llm.response_parser import ParsingRequest
        from ..rag import EmbeddingsManager, VectorStore, Retriever
        from ..storage import ProjectLoader, SessionStore, DbManager
        from ..security import Guardrails

        self.config = config
        self.ollama_client = OllamaClient(config)
        self.prompt_formatter = PromptFormatter(config)
        self.response_parser = ResponseParser()
        self.guardrails = Guardrails()
        self.project_loader = ProjectLoader(config)

        db_manager = DbManager(config.DATABASE_PATH)
        self.session_store = SessionStore(db_manager)

        embeddings_manager = EmbeddingsManager(config)
        vector_store = VectorStore(config)
        self.rag_retriever = Retriever(config, embeddings_manager, vector_store)

    def execute(self, request: PlanRequest) -> PlanResult:
        """Execute PLAN pipeline with 6-step algorithm"""
        plan_id = str(uuid.uuid4())
        start_time = time.time()

        try:
            if not self.validate_input(request):
                return PlanResult(
                    plan_id=plan_id,
                    status='error',
                    error="Invalid request"
                )

            guard_result = self.guardrails.validate_prompt(request.prompt)
            if not guard_result['is_safe']:
                return PlanResult(
                    plan_id=plan_id,
                    status='error',
                    error=f"Prompt rejected: {guard_result['reason']}"
                )

            self._stream_status(request.session_id, 'Analyzing project')

            project_structure = self.project_loader.get_structure(request.project_path)
            local_md = None
            if request.use_local_md:
                local_md = self.project_loader.load_local_md(request.project_path)

            self._stream_status(request.session_id, 'Searching similar tasks')

            rag_result = self.rag_retriever.retrieve(request.prompt, top_k=3)
            rag_results_used = len(rag_result['documents'])

            clarifications = 0
            max_clarifications = 3 if request.pipeline_level == 'full' else 1

            context_data = {
                'local_md': local_md,
                'rag_results': rag_result['documents'],
                'project_structure': project_structure
            }

            for i in range(max_clarifications):
                clarif_req = self.prompt_formatter.create_request(
                    system_prompt_name='plan_clarification.txt',
                    user_input=request.prompt,
                    context_data=context_data
                )

                assembled = self.prompt_formatter.format_prompt(clarif_req)

                llm_req = self.ollama_client.create_request(
                    system_prompt=assembled.system_prompt,
                    user_prompt=assembled.user_prompt,
                    temperature=self.config.LLM_TEMPERATURE,
                    top_p=self.config.LLM_TOP_P,
                    top_k=self.config.LLM_TOP_K,
                    num_predict=256,
                    num_ctx=4096
                )

                llm_response = self.ollama_client.generate(llm_req)
                if llm_response.error:
                    return PlanResult(
                        plan_id=plan_id,
                        status='error',
                        error=f"LLM error: {llm_response.error}"
                    )

                parsed = self.response_parser.parse(
                    _create_parsing_request(llm_response.text, 'json')
                )

                if parsed.valid and isinstance(parsed.content, dict) and 'questions' in parsed.content:
                    self._stream_question(request.session_id, parsed.content['questions'])
                    clarifications += 1
                else:
                    break

            self._stream_status(request.session_id, 'Generating plan')

            plan_req = self.prompt_formatter.create_request(
                system_prompt_name='plan_analysis.txt',
                user_input=request.prompt,
                context_data=context_data
            )

            assembled = self.prompt_formatter.format_prompt(plan_req)

            llm_req = self.ollama_client.create_request(
                system_prompt=assembled.system_prompt,
                user_prompt=assembled.user_prompt,
                temperature=self.config.LLM_TEMPERATURE,
                top_p=self.config.LLM_TOP_P,
                top_k=self.config.LLM_TOP_K,
                num_predict=256,
                num_ctx=4096
            )

            llm_response = self.ollama_client.generate(llm_req)
            if llm_response.error:
                return PlanResult(
                    plan_id=plan_id,
                    status='error',
                    error=f"LLM error: {llm_response.error}"
                )

            parsed = self.response_parser.parse(
                _create_parsing_request(llm_response.text, 'json')
            )

            if not parsed.valid:
                return PlanResult(
                    plan_id=plan_id,
                    status='error',
                    error="Failed to parse plan"
                )

            plan = parsed.content

            self._stream_status(request.session_id, 'Validating plan')

            validation_req = self.prompt_formatter.create_request(
                system_prompt_name='plan_validation.txt',
                user_input=str(plan),
                context_data={'local_md': f"Original prompt: {request.prompt}"}
            )

            assembled = self.prompt_formatter.format_prompt(validation_req)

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

            self.session_store.save_plan(
                session_id=request.session_id,
                plan={
                    'plan_id': plan_id,
                    'plan_content': plan,
                    'original_prompt': request.prompt,
                    'project_path': request.project_path,
                    'created_at': time.time()
                }
            )

            execution_time = int((time.time() - start_time) * 1000)

            return PlanResult(
                plan_id=plan_id,
                status='success',
                plan=plan,
                clarifications_asked=clarifications,
                rag_results_used=rag_results_used,
                execution_time_ms=execution_time
            )

        except Exception as e:
            logger.error(f"Plan pipeline error: {e}", exc_info=True)
            return PlanResult(
                plan_id=plan_id,
                status='error',
                error=str(e)
            )

    def validate_input(self, request: PlanRequest) -> bool:
        """Validate PlanRequest"""
        if not request.prompt or len(request.prompt) > 5000:
            return False
        return True

    def format_output(self, result: PlanResult) -> Dict:
        """Format for API response"""
        return {
            'plan_id': result.plan_id,
            'status': result.status,
            'plan': result.plan,
            'clarifications_asked': result.clarifications_asked,
            'rag_results_used': result.rag_results_used,
            'execution_time_ms': result.execution_time_ms,
            'error': result.error
        }

    def _stream_status(self, session_id: str, phase: str):
        """Stream status to client"""
        logger.info(f"PlanPipeline [{session_id}]: {phase}")

    def _stream_question(self, session_id: str, questions: List[Dict]):
        """Stream clarification questions to client"""
        logger.info(f"PlanPipeline [{session_id}]: {len(questions)} questions")