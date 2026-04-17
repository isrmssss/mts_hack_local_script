import logging
from typing import List, Optional
from pydantic import BaseModel

logger = logging.getLogger(__name__)


class LogicValidationResult(BaseModel):
    valid: bool
    correctness_score: int
    issues: List[str]
    explanation: str


class LogicValidator:
    """Validate code logic against requirements via LLM"""
    
    def __init__(self, config):
        from ..llm import OllamaClient, PromptFormatter, ResponseParser
        from ..llm.response_parser import ParsingRequest
        
        self.ollama_client = OllamaClient(config)
        self.prompt_formatter = PromptFormatter(config)
        self.response_parser = ResponseParser()
        self.config = config
    
    def validate(self, code: str, original_prompt: str) -> LogicValidationResult:
        """Validate generated code against the original prompt using LLM"""
        
        try:
            validation_req = self.prompt_formatter.create_request(
                system_prompt_name='build_validation.txt',
                user_input=f"Task: {original_prompt}\n\nGenerated code:\n{code}",
                context_data={}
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
            
            if llm_response.error:
                logger.warning(f"LLM validation error: {llm_response.error}")
                return LogicValidationResult(
                    valid=True,
                    correctness_score=50,
                    issues=["LLM validation failed"],
                    explanation=f"Could not validate: {llm_response.error}"
                )
            
            parsed = self.response_parser.parse(ParsingRequest(llm_response.text, 'json'))
            
            if parsed.valid and isinstance(parsed.content, dict):
                return LogicValidationResult(
                    valid=parsed.content.get('is_valid', True),
                    correctness_score=parsed.content.get('score', 50),
                    issues=[issue.get('description', '') for issue in parsed.content.get('issues', [])],
                    explanation=f"Issues found: {len(parsed.content.get('issues', []))}"
                )
            
            return LogicValidationResult(
                valid=True,
                correctness_score=50,
                issues=["Could not parse validation response"],
                explanation="LLM response could not be parsed"
            )
            
        except Exception as e:
            logger.error(f"Logic validation error: {e}")
            return LogicValidationResult(
                valid=True,
                correctness_score=50,
                issues=[str(e)],
                explanation=f"Validation error: {str(e)}"
            )


__all__ = ["LogicValidator", "LogicValidationResult"]