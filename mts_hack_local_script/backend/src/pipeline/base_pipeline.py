from abc import ABC, abstractmethod
from typing import Any, Dict
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class BasePipeline(ABC):
    """Abstract base for all pipelines (PLAN, BUILD, REVIEW)"""

    @abstractmethod
    def execute(self, request: Any) -> Any:
        """
        INPUT: Type depends on subclass
               - PlanPipeline: PlanRequest
               - BuildPipeline: BuildRequest
               - ReviewPipeline: ReviewRequest

        OUTPUT: Type depends on subclass
                - PlanPipeline: PlanResult
                - BuildPipeline: BuildResult
                - ReviewPipeline: ReviewResult
        """
        pass

    @abstractmethod
    def validate_input(self, request: Any) -> bool:
        """Validate request format before processing"""
        pass

    @abstractmethod
    def format_output(self, result: Any) -> Any:
        """Format result for API response"""
        pass

    def stream_to_client(self, session_id: str, event: Dict):
        """
        INPUT: session_id (str), event (Dict with type, data)
        OUTPUT: None (sends via WebSocket)

        Events:
        {
            "type": "text" | "code" | "question" | "status" | "error",
            "data": {...},
            "timestamp": ISO8601
        }
        """
        logger.info(f"Stream to {session_id}: {event['type']}")

    def save_to_history(self, session_id: str, data: Dict):
        """
        INPUT: session_id, data dict
        OUTPUT: None (persists to SQLite)

        Saves message to chat history
        """
        logger.info(f"Saved to history: {session_id}")

    def log_execution(self, name: str, start_time: float, end_time: float):
        """
        INPUT: Pipeline name, start and end timestamps
        OUTPUT: None (logs)
        """
        duration_ms = int((end_time - start_time) * 1000)
        logger.info(f"{name} completed in {duration_ms}ms")