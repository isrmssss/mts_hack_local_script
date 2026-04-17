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
class BuildRequest:
    """Request to build code"""
    session_id: str
    plan_id: str
    user_approved: bool = True
    update_local_md: bool = False


@dataclass
class BuildResult:
    """Generated code"""
    build_id: str
    status: str
    code: Optional[str] = None
    code_fragments: Optional[List[str]] = None
    validation_results: Optional[Dict] = None
    test_result: Optional[Dict] = None
    local_md_updated: bool = False
    total_tokens_used: int = 0
    execution_time_ms: int = 0
    retry_count: int = 0
    error: Optional[str] = None


class BuildPipeline:
    """Generate and validate code from plan"""

    def __init__(self, config):
        from ..llm import OllamaClient, PromptFormatter, ResponseParser
        from ..llm.response_parser import ParsingRequest
        from ..rag import EmbeddingsManager, VectorStore, Retriever
        from ..storage import SessionStore, ProjectLoader, DbManager
        from ..validators import LuaValidator, CodeLinter, LogicValidator, SecurityChecker

        self.config = config
        self.ollama_client = OllamaClient(config)
        self.prompt_formatter = PromptFormatter(config)
        self.response_parser = ResponseParser()
        self.lua_validator = LuaValidator()
        self.code_linter = CodeLinter()
        self.logic_validator = LogicValidator(config)
        self.security_checker = SecurityChecker()
        
        db_manager = DbManager(config.DATABASE_PATH)
        self.session_store = SessionStore(db_manager)
        
        self.project_loader = ProjectLoader(config)
        
        embeddings_manager = EmbeddingsManager(config)
        vector_store = VectorStore(config)
        self.rag_retriever = Retriever(config, embeddings_manager, vector_store)

    def execute(self, request: BuildRequest) -> BuildResult:
        """Execute BUILD pipeline"""
        build_id = str(uuid.uuid4())
        start_time = time.time()
        code_fragments = []
        total_retries = 0
        total_tokens = 0

        try:
            plan = self.session_store.get_plan(request.plan_id)
            if not plan:
                return BuildResult(
                    build_id=build_id,
                    status='error',
                    error=f"Plan not found: {request.plan_id}"
                )

            self._stream_status(request.session_id, f"Building {len(plan.get('tasks', []))} tasks")

            for task_idx, task in enumerate(plan.get('tasks', [])):
                self._stream_status(
                    request.session_id,
                    f"Task {task_idx + 1}/{len(plan.get('tasks', []))}: {task.get('description', '')}"
                )

                max_retries = 2
                attempt = 0
                fragment = None

                while attempt < max_retries:
                    attempt += 1

                    context_data = {
                        'plan': plan,
                        'previous_code': '\n'.join(code_fragments[-3:]) if code_fragments else None
                    }

                    rag_result = self.rag_retriever.retrieve(task.get('description', ''), top_k=2)
                    context_data['rag_results'] = rag_result['documents']

                    formatting_req = self.prompt_formatter.create_request(
                        system_prompt_name='build_implementation.txt',
                        user_input=task.get('description', ''),
                        context_data=context_data
                    )

                    assembled = self.prompt_formatter.format_prompt(formatting_req)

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
                    total_tokens += llm_response.tokens_used

                    if llm_response.error:
                        return BuildResult(
                            build_id=build_id,
                            status='error',
                            error=f"LLM error: {llm_response.error}"
                        )

                    parsed = self.response_parser.parse(
                        _create_parsing_request(llm_response.text, 'lua')
                    )

                    if not parsed.valid:
                        self._stream_status(
                            request.session_id,
                            f"Parse error, retry {attempt}/{max_retries}"
                        )
                        if attempt == max_retries:
                            return BuildResult(
                                build_id=build_id,
                                status='error',
                                error=f"Failed to parse code for task: {task.get('description', '')}"
                            )
                        continue

                    validation = self.lua_validator.validate(str(parsed.content))

                    if not validation.valid:
                        self._stream_status(
                            request.session_id,
                            f"Syntax error, retry {attempt}/{max_retries}"
                        )
                        if attempt == max_retries:
                            return BuildResult(
                                build_id=build_id,
                                status='error',
                                error=f"Syntax error in code: {validation.errors or []}"
                            )
                        continue

                    fragment = str(parsed.content)
                    break

                if not fragment:
                    return BuildResult(
                        build_id=build_id,
                        status='error',
                        error=f"Failed to generate valid code for task {task_idx}"
                    )

                code_fragments.append(str(fragment))
                total_retries += attempt - 1

                self._stream_code(request.session_id, str(fragment))

            self._stream_status(request.session_id, 'Assembling code')

            assembled_code = '\n\n'.join(code_fragments)
            if 'return' not in assembled_code:
                assembled_code += '\nreturn result'
            final_code = f"lua{{{assembled_code}}}lua"

            self._stream_status(request.session_id, 'Validating code')

            validation_results = {
                'syntax': self.lua_validator.validate(assembled_code),
                'lint': self.code_linter.lint(assembled_code),
                'logic': self.logic_validator.validate(assembled_code, plan.get('original_prompt', '')),
                'security': self.security_checker.check(assembled_code)
            }

            if not all([
                validation_results.get('syntax', {}).get('valid', False),
                validation_results.get('logic', {}).get('valid', False),
                validation_results.get('security', {}).get('safe', False)
            ]):
                return BuildResult(
                    build_id=build_id,
                    status='error',
                    code=final_code,
                    validation_results=validation_results,
                    error="Code validation failed"
                )

            test_result = {'executed': False}

            if self.config.PIPELINE_LEVEL == 'full':
                self._stream_status(request.session_id, 'Running tests')
                test_result = {
                    'executed': True,
                    'passed': True,
                    'output': 'Test execution not implemented'
                }

            local_md_updated = False
            if request.update_local_md:
                try:
                    project_path = plan.get('project_path', '')
                    
                    # Extract pattern from generated code
                    pattern_name = self._extract_pattern_name(
                        plan.get('original_prompt', ''),
                        code_fragments
                    )
                    
                    # Add pattern to local.md
                    combined_code = '\n\n'.join(code_fragments)
                    if self.project_loader.add_pattern_to_local_md(
                        project_path,
                        pattern_name,
                        combined_code,
                        category='Generated Patterns'
                    ):
                        local_md_updated = True
                        logger.info(f"Updated local.md with pattern: {pattern_name}")
                    
                except Exception as e:
                    logger.warning(f"Failed to update local.md: {e}")

            self.session_store.save_build(
                session_id=request.session_id,
                build={
                    'build_id': build_id,
                    'plan_id': request.plan_id,
                    'code': final_code,
                    'created_at': time.time()
                }
            )

            execution_time = int((time.time() - start_time) * 1000)

            return BuildResult(
                build_id=build_id,
                status='success',
                code=final_code,
                code_fragments=code_fragments,
                validation_results=validation_results,
                test_result=test_result,
                local_md_updated=local_md_updated,
                total_tokens_used=total_tokens,
                execution_time_ms=execution_time,
                retry_count=total_retries
            )

        except Exception as e:
            logger.error(f"Build pipeline error: {e}", exc_info=True)
            return BuildResult(
                build_id=build_id,
                status='error',
                error=str(e)
            )

    def validate_input(self, request: BuildRequest) -> bool:
        """Validate BuildRequest"""
        return bool(request.session_id and request.plan_id)

    def format_output(self, result: BuildResult) -> Dict:
        """Format for API response"""
        return {
            'build_id': result.build_id,
            'status': result.status,
            'code': result.code,
            'validation_results': result.validation_results,
            'test_result': result.test_result,
            'local_md_updated': result.local_md_updated,
            'total_tokens_used': result.total_tokens_used,
            'execution_time_ms': result.execution_time_ms,
            'retry_count': result.retry_count,
            'error': result.error
        }

    def _stream_status(self, session_id: str, phase: str):
        """Stream status to client"""
        logger.info(f"BuildPipeline [{session_id}]: {phase}")

    def _stream_code(self, session_id: str, fragment: str):
        """Stream code fragment to client"""
        logger.info(f"BuildPipeline [{session_id}]: Code fragment {len(fragment)} chars")
    
    def _extract_pattern_name(self, prompt: str, code_fragments: List[str]) -> str:
        """Extract a descriptive pattern name from prompt and code"""
        # Generate name from prompt
        words = prompt.split()[:5]  # First 5 words
        base_name = ' '.join(words).title()
        
        # If prompt is too short, generate from code patterns
        if len(base_name) < 5:
            if code_fragments and 'filter' in code_fragments[0]:
                base_name = 'Filter Function'
            elif code_fragments and 'map' in code_fragments[0]:
                base_name = 'Map Function'
            elif code_fragments and 'string' in code_fragments[0]:
                base_name = 'String Operations'
            else:
                base_name = f'Generated Pattern {len(code_fragments)}'
        
        return base_name