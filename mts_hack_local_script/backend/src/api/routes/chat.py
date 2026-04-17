from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import uuid
import logging
import json

from ...pipeline.plan_pipeline import PlanRequest, PlanPipeline
from ...pipeline.build_pipeline import BuildRequest, BuildPipeline
from ...config import config
from ...storage import SessionStore, DbManager

logger = logging.getLogger(__name__)

router = APIRouter()


class ChatMessageRequest(BaseModel):
    session_id: str
    prompt: str
    mode: str = "plan"
    context: Optional[Dict[str, Any]] = None


class ChatMessageResponse(BaseModel):
    message_id: str
    status: str
    content: str
    code: Optional[str] = None
    timestamp: str


class SessionManager:
    """Manages WebSocket connections for chat sessions"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"Client connected to session: {session_id}")
    
    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
            logger.info(f"Client disconnected from session: {session_id}")
    
    async def send_message(self, session_id: str, event: Dict[str, Any]):
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_json(event)
    
    async def send_status(self, session_id: str, phase: str):
        await self.send_message(session_id, {
            "type": "status",
            "data": {"phase": phase},
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_text(self, session_id: str, content: str):
        await self.send_message(session_id, {
            "type": "text",
            "data": {"content": content},
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_code(self, session_id: str, code: str):
        await self.send_message(session_id, {
            "type": "code",
            "data": {"code": code},
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_question(self, session_id: str, question: Dict[str, Any]):
        await self.send_message(session_id, {
            "type": "question",
            "data": question,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def send_error(self, session_id: str, message: str):
        await self.send_message(session_id, {
            "type": "error",
            "data": {"message": message},
            "timestamp": datetime.utcnow().isoformat()
        })


session_manager = SessionManager()


@router.post("/message", response_model=ChatMessageResponse)
async def send_message(request: ChatMessageRequest):
    """Send a chat message and get response (non-streaming)"""
    try:
        message_id = str(uuid.uuid4())
        
        if request.mode == "plan":
            pipeline = PlanPipeline(config)
            plan_request = PlanRequest(
                session_id=request.session_id,
                prompt=request.prompt,
                project_path=request.context.get("project_path", "") if request.context else "",
                use_local_md=request.context.get("use_local_md", True) if request.context else True,
                pipeline_level=request.context.get("pipeline_level", "full") if request.context else "full"
            )
            
            result = pipeline.execute(plan_request)
            
            return ChatMessageResponse(
                message_id=message_id,
                status=result.status,
                content=json.dumps(result.plan) if result.plan else "",
                timestamp=datetime.utcnow().isoformat()
            )
            
        elif request.mode == "build":
            pipeline = BuildPipeline(config)
            build_request = BuildRequest(
                session_id=request.session_id,
                plan_id=request.context.get("plan_id", "") if request.context else "",
                user_approved=request.context.get("user_approved", True) if request.context else True,
                update_local_md=request.context.get("update_local_md", False) if request.context else False
            )
            
            result = pipeline.execute(build_request)
            
            return ChatMessageResponse(
                message_id=message_id,
                status=result.status,
                content="",
                code=result.code,
                timestamp=datetime.utcnow().isoformat()
            )
            
        else:
            return ChatMessageResponse(
                message_id=message_id,
                status="error",
                content="Unknown mode. Use 'plan' or 'build'.",
                timestamp=datetime.utcnow().isoformat()
            )
            
    except Exception as e:
        logger.error(f"Chat message error: {e}", exc_info=True)
        return ChatMessageResponse(
            message_id=str(uuid.uuid4()),
            status="error",
            content=str(e),
            timestamp=datetime.utcnow().isoformat()
        )


@router.get("/history/{session_id}")
async def get_history(session_id: str):
    """Get chat history for a session"""
    try:
        session_store = SessionStore()
        messages = session_store.get_messages(session_id)
        return {"messages": messages}
    except Exception as e:
        logger.error(f"Get history error: {e}")
        return {"messages": []}


@router.delete("/history/{session_id}")
async def clear_history(session_id: str):
    """Clear chat history for a session"""
    try:
        session_store = SessionStore()
        session_store.clear_messages(session_id)
        return {"status": "cleared"}
    except Exception as e:
        logger.error(f"Clear history error: {e}")
        return {"status": "error", "message": str(e)}


@router.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time chat"""
    await session_manager.connect(session_id, websocket)
    
    try:
        while True:
            data = await websocket.receive_json()
            message_type = data.get("type", "message")
            
            if message_type == "message":
                text = data.get("data", {}).get("text", "")
                await handle_websocket_message(session_id, text, websocket)
                
            elif message_type == "permission_answer":
                answer = data.get("data", {}).get("answer", "")
                await handle_websocket_message(session_id, answer, websocket)
                
    except WebSocketDisconnect:
        session_manager.disconnect(session_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        await session_manager.send_error(session_id, str(e))
        session_manager.disconnect(session_id)


async def handle_websocket_message(session_id: str, text: str, websocket: WebSocket):
    """Handle incoming WebSocket message"""
    try:
        await session_manager.send_status(session_id, "Processing...")
        
        pipeline = PlanPipeline(config)
        plan_request = PlanRequest(
            session_id=session_id,
            prompt=text,
            project_path="",
            use_local_md=True,
            pipeline_level="full"
        )
        
        result = pipeline.execute(plan_request)
        
        if result.status == "success" and result.plan:
            await session_manager.send_text(session_id, "Plan generated successfully!")
            await session_manager.send_code(session_id, json.dumps(result.plan, indent=2))
        else:
            await session_manager.send_text(session_id, f"Error: {result.error or 'Unknown error'}")
            
    except Exception as e:
        logger.error(f"Handle message error: {e}", exc_info=True)
        await session_manager.send_error(session_id, str(e))
