from dataclasses import dataclass
from typing import Optional
import requests
import logging
import time

logger = logging.getLogger(__name__)


@dataclass
class LLMRequest:
    system_prompt: str
    user_prompt: str
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40
    num_predict: int = 256
    num_ctx: int = 4096
    timeout_seconds: int = 30


@dataclass
class LLMResponse:
    text: str
    tokens_used: int
    stop_reason: str
    execution_time_ms: int
    error: Optional[str] = None
    model_used: str = "llama3.2:3b"


class OllamaClient:
    def __init__(self, config):
        self.host = config.OLLAMA_HOST
        self.model = config.OLLAMA_MODEL
        self.timeout = 30

    def create_request(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        top_p: float = 0.9,
        top_k: int = 40,
        num_predict: int = 256,
        num_ctx: int = 4096,
        timeout_seconds: int = 30
    ) -> 'LLMRequest':
        """Создать LLMRequest из параметров"""
        return LLMRequest(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            num_predict=num_predict,
            num_ctx=num_ctx,
            timeout_seconds=timeout_seconds
        )

    def generate(self, request: LLMRequest) -> LLMResponse:
        if not request.system_prompt or not request.user_prompt:
            return LLMResponse(
                text="",
                tokens_used=0,
                stop_reason="error",
                execution_time_ms=0,
                error="Empty prompts not allowed"
            )

        payload = {
            "model": self.model,
            "prompt": f"{request.system_prompt}\n\n{request.user_prompt}",
            "stream": False,
            "options": {
                "temperature": request.temperature,
                "top_p": request.top_p,
                "top_k": request.top_k,
                "num_predict": request.num_predict,
                "num_ctx": request.num_ctx,
            }
        }

        start_time = time.time()
        try:
            response = requests.post(
                f"{self.host}/api/generate",
                json=payload,
                timeout=request.timeout_seconds
            )
            response.raise_for_status()

            result = response.json()
            execution_time = int((time.time() - start_time) * 1000)

            return LLMResponse(
                text=result.get("response", ""),
                tokens_used=result.get("eval_count", 0),
                stop_reason=result.get("stop_reason", "stop"),
                execution_time_ms=execution_time,
                error=None
            )

        except requests.Timeout:
            return LLMResponse(
                text="",
                tokens_used=0,
                stop_reason="error",
                execution_time_ms=int((time.time() - start_time) * 1000),
                error="Ollama request timeout"
            )
        except requests.ConnectionError as e:
            logger.error(f"Ollama connection error: {e}")
            return LLMResponse(
                text="",
                tokens_used=0,
                stop_reason="error",
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=f"Connection error: {str(e)}"
            )
        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            return LLMResponse(
                text="",
                tokens_used=0,
                stop_reason="error",
                execution_time_ms=int((time.time() - start_time) * 1000),
                error=str(e)
            )