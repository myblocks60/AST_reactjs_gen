"""
Coding Agent Backend - FastAPI Entry Point
==========================================
Main server file that ties together:
- REST API endpoints
- WebSocket for real-time communication
- LLM orchestration
- AST parsing and validation
"""

import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from api.routes import router as api_router
from api.websocket import router as ws_router

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    print("🚀 Coding Agent Backend Starting...")
    print(f"   LLM Provider: {os.getenv('LLM_PROVIDER', 'groq')}")
    print(f"   Model: {os.getenv('LLM_MODEL', 'llama-3.3-70b-versatile')}")
    yield
    print("👋 Coding Agent Backend Shutting Down...")

# Create FastAPI app
app = FastAPI(
    title="AI Coding Agent",
    description="LLM + AST + LSP powered coding assistant",
    version="0.1.0",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Vite default ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api_router, prefix="/api", tags=["API"])
app.include_router(ws_router, prefix="/ws", tags=["WebSocket"])

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "AI Coding Agent",
        "version": "0.1.0"
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "llm_provider": os.getenv("LLM_PROVIDER", "groq"),
        "llm_model": os.getenv("LLM_MODEL", "llama-3.3-70b-versatile"),
        "ast_parser": "tree-sitter",
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "true").lower() == "true"
    )
