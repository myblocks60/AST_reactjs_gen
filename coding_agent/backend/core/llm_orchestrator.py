"""
LLM Orchestrator
================
Manages all LLM interactions with support for multiple providers.
Currently supports: Groq, OpenAI (easily extensible to Claude, etc.)

Key Features:
- Provider-agnostic design
- Streaming support
- Self-healing code generation
- Architect/Editor pattern (two-step generation)
"""

import os
from typing import Optional, Dict, Any, AsyncGenerator
from groq import Groq
from openai import OpenAI


class LLMOrchestrator:
    """
    Orchestrates LLM calls for code generation and assistance.
    Uses Groq by default (fast, free tier available).
    """
    
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "groq")
        self.model = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
        
        # Initialize client based on provider
        if self.provider == "groq":
            self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        elif self.provider == "openai":
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
        
        # System prompts for different tasks
        self.system_prompts = {
            "code_generation": """You are an expert software engineer and coding assistant.
When asked to write code:
1. Write clean, well-documented, production-ready code
2. Follow best practices for the specified language
3. Include type hints (for Python) or types (for TypeScript)
4. Add brief comments explaining complex logic
5. Return ONLY the code, no explanations unless asked

Always respond with valid, syntactically correct code.""",

            "code_fixing": """You are a code debugger and fixer.
You will receive code that has syntax errors.
Your job is to:
1. Identify the errors
2. Fix them while preserving the original intent
3. Return the corrected code only

Do NOT change the logic, only fix syntax issues.""",

            "architect": """You are a senior software architect.
When given a task:
1. Break it down into smaller steps
2. Identify which files need to be modified
3. Describe what changes are needed
4. Consider edge cases and error handling

Respond with a structured plan, NOT code.""",

            "chat": """You are a helpful coding assistant.
You help developers with:
- Explaining code concepts
- Debugging issues
- Suggesting improvements
- Answering programming questions

Be concise but thorough. Use code examples when helpful."""
        }
    
    async def generate_code(
        self,
        prompt: str,
        language: str = "python",
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate code based on user prompt.
        Returns dict with 'code' and optional 'explanation'.
        """
        # Build the full prompt
        full_prompt = f"Language: {language}\n\n"
        if context:
            full_prompt += f"Context:\n{context}\n\n"
        full_prompt += f"Task: {prompt}"
        
        # Call LLM
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompts["code_generation"]},
                {"role": "user", "content": full_prompt}
            ],
            temperature=0.2,  # Low temp for more deterministic code
            max_tokens=4096
        )
        
        code = response.choices[0].message.content
        
        # Clean up markdown code blocks if present
        code = self._clean_code_block(code, language)
        
        return {
            "code": code,
            "explanation": None,
            "tokens_used": response.usage.total_tokens if response.usage else 0
        }
    
    async def fix_code(
        self,
        code: str,
        errors: list,
        language: str = "python"
    ) -> Dict[str, Any]:
        """
        Fix syntax errors in code (self-healing loop).
        """
        error_text = "\n".join(errors)
        prompt = f"""Fix the following {language} code that has these errors:

ERRORS:
{error_text}

CODE:
```{language}
{code}
```

Return ONLY the fixed code, no explanations."""
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompts["code_fixing"]},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=4096
        )
        
        fixed_code = response.choices[0].message.content
        fixed_code = self._clean_code_block(fixed_code, language)
        
        return {"code": fixed_code}
    
    async def chat(self, message: str) -> str:
        """
        Simple chat for coding questions.
        """
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompts["chat"]},
                {"role": "user", "content": message}
            ],
            temperature=0.7,
            max_tokens=2048
        )
        
        return response.choices[0].message.content
    
    async def stream_generate(self, prompt: str) -> AsyncGenerator[str, None]:
        """
        Stream LLM response for real-time display.
        Yields chunks as they arrive.
        """
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompts["chat"]},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2048,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    async def architect_plan(
        self,
        request: str,
        codebase_info: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Architect step: Plan what changes are needed.
        Returns a structured plan, not code.
        """
        prompt = f"User Request: {request}"
        if codebase_info:
            prompt += f"\n\nCodebase Info:\n{codebase_info}"
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.system_prompts["architect"]},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
            max_tokens=2048
        )
        
        return {
            "plan": response.choices[0].message.content,
            "tokens_used": response.usage.total_tokens if response.usage else 0
        }
    
    def _clean_code_block(self, text: str, language: str) -> str:
        """
        Remove markdown code block wrappers if present.
        LLMs often wrap code in ```python ... ```
        """
        text = text.strip()
        
        # Check for code block markers
        markers = [f"```{language}", "```"]
        for marker in markers:
            if text.startswith(marker):
                text = text[len(marker):]
                break
        
        if text.endswith("```"):
            text = text[:-3]
        
        return text.strip()
