from fastapi import WebSocket
from typing import Dict, Any


class ChatWebSocket:
    """WebSocket handler for real-time chat"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, session_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[session_id] = websocket
    
    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]
    
    async def send(self, session_id: str, event: Dict[str, Any]):
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_json(event)


chat_ws = ChatWebSocket()