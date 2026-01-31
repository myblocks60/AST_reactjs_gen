"""
WebSocket API
=============
Real-time communication for:
- Streaming LLM responses
- Live code validation
- File change notifications
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
import json

from core.llm_orchestrator import LLMOrchestrator

router = APIRouter()

# Connection manager for multiple clients
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✅ Client connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"❌ Client disconnected. Total: {len(self.active_connections)}")
    
    async def send_message(self, websocket: WebSocket, message: dict):
        await websocket.send_json(message)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()
llm = LLMOrchestrator()


@router.websocket("/chat")
async def websocket_chat(websocket: WebSocket):
    """
    WebSocket endpoint for streaming chat responses.
    Enables real-time, token-by-token LLM output.
    """
    await manager.connect(websocket)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "chat":
                prompt = message.get("content", "")
                
                # Send acknowledgment
                await manager.send_message(websocket, {
                    "type": "status",
                    "content": "Processing..."
                })
                
                # Stream response
                async for chunk in llm.stream_generate(prompt):
                    await manager.send_message(websocket, {
                        "type": "chunk",
                        "content": chunk
                    })
                
                # Send completion signal
                await manager.send_message(websocket, {
                    "type": "complete",
                    "content": ""
                })
            
            elif message.get("type") == "validate":
                # Real-time validation (can be extended)
                code = message.get("code", "")
                language = message.get("language", "python")
                
                # TODO: Add AST validation here
                await manager.send_message(websocket, {
                    "type": "validation",
                    "is_valid": True,
                    "errors": []
                })
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        await manager.send_message(websocket, {
            "type": "error",
            "content": str(e)
        })
        manager.disconnect(websocket)
