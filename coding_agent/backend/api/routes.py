"""
REST API Routes
===============
Endpoints for:
- Code generation requests
- AST parsing/validation
- File operations
- Project management
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List

from core.llm_orchestrator import LLMOrchestrator
from core.ast_parser import ASTParser

router = APIRouter()

# Initialize services
llm = LLMOrchestrator()
ast_parser = ASTParser()


# ==================== Request/Response Models ====================

class GenerateCodeRequest(BaseModel):
    prompt: str
    language: str = "python"
    context: Optional[str] = None
    file_path: Optional[str] = None

class GenerateCodeResponse(BaseModel):
    code: str
    language: str
    is_valid: bool
    errors: List[str] = []
    explanation: Optional[str] = None

class ValidateCodeRequest(BaseModel):
    code: str
    language: str = "python"

class ValidateCodeResponse(BaseModel):
    is_valid: bool
    errors: List[str] = []
    functions: List[str] = []
    imports: List[str] = []


# ==================== Endpoints ====================

@router.post("/generate", response_model=GenerateCodeResponse)
async def generate_code(request: GenerateCodeRequest):
    """
    Generate code using LLM, then validate with AST.
    This is the core "coding agent" loop.
    """
    try:
        # Step 1: Generate code with LLM
        result = await llm.generate_code(
            prompt=request.prompt,
            language=request.language,
            context=request.context
        )
        
        # Step 2: Validate with AST
        validation = ast_parser.validate_syntax(
            code=result["code"],
            language=request.language
        )
        
        # Step 3: If invalid, ask LLM to fix (self-healing loop)
        if not validation["is_valid"] and validation["errors"]:
            fixed_result = await llm.fix_code(
                code=result["code"],
                errors=validation["errors"],
                language=request.language
            )
            result["code"] = fixed_result["code"]
            # Re-validate
            validation = ast_parser.validate_syntax(
                code=result["code"],
                language=request.language
            )
        
        return GenerateCodeResponse(
            code=result["code"],
            language=request.language,
            is_valid=validation["is_valid"],
            errors=validation.get("errors", []),
            explanation=result.get("explanation")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate", response_model=ValidateCodeResponse)
async def validate_code(request: ValidateCodeRequest):
    """
    Validate code syntax using Tree-sitter AST parser.
    Returns structural information about the code.
    """
    try:
        validation = ast_parser.validate_syntax(
            code=request.code,
            language=request.language
        )
        
        # Extract functions and imports
        if validation["is_valid"]:
            functions = ast_parser.extract_functions(
                code=request.code,
                language=request.language
            )
            imports = ast_parser.extract_imports(
                code=request.code,
                language=request.language
            )
        else:
            functions = []
            imports = []
        
        return ValidateCodeResponse(
            is_valid=validation["is_valid"],
            errors=validation.get("errors", []),
            functions=functions,
            imports=imports
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models")
async def list_models():
    """List available LLM models"""
    return {
        "current_provider": llm.provider,
        "current_model": llm.model,
        "available_models": {
            "groq": [
                "llama-3.3-70b-versatile",
                "llama-3.1-8b-instant",
                "mixtral-8x7b-32768",
                "gemma2-9b-it"
            ],
            "openai": [
                "gpt-4-turbo-preview",
                "gpt-4",
                "gpt-3.5-turbo"
            ]
        }
    }


@router.post("/chat")
async def chat(message: dict):
    """
    Simple chat endpoint for conversational coding help.
    Returns streamed response for real-time feel.
    """
    try:
        response = await llm.chat(message.get("content", ""))
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
