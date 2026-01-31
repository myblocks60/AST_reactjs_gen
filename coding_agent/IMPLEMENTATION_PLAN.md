# AI Coding Agent - Implementation Plan

> **Project**: Full-stack coding agent with LLM + AST + LSP
> **Stack**: ReactJS (Frontend) + FastAPI (Backend)
> **LLM Provider**: Groq (Llama 3.3 70B) — Fast, Free Tier

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        USER INTERFACE (React)                            │
│  ┌──────────────────────┐       ┌─────────────────────────────────┐     │
│  │    Monaco Editor     │       │       Chat Interface            │     │
│  │  • Syntax Highlight  │       │  • Natural Language Input       │     │
│  │  • Real-time Errors  │       │  • Streaming Responses          │     │
│  │  • Custom Dark Theme │       │  • Code Block Rendering         │     │
│  └──────────────────────┘       └─────────────────────────────────┘     │
└───────────────────────────┬─────────────────────────────────────────────┘
                            │
                    REST API + WebSocket
                            │
┌───────────────────────────▼─────────────────────────────────────────────┐
│                        BACKEND (FastAPI)                                 │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │                    Code Intelligence Layer                      │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐      │     │
│  │  │  AST Parser  │  │  LSP Client  │  │   Diff Engine    │      │     │
│  │  │ (Tree-sitter)│  │  (Phase 3)   │  │ (SEARCH/REPLACE) │      │     │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘      │     │
│  └────────────────────────────────────────────────────────────────┘     │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │                         AI Layer                                │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐      │     │
│  │  │     LLM      │  │   Context    │  │   Repository     │      │     │
│  │  │ Orchestrator │  │   Manager    │  │     Mapper       │      │     │
│  │  │   (Groq)     │  │              │  │   (Phase 2)      │      │     │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘      │     │
│  └────────────────────────────────────────────────────────────────┘     │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐     │
│  │                        Storage Layer                            │     │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐      │     │
│  │  │  Vector DB   │  │ File System  │  │ Git Integration  │      │     │
│  │  │ (ChromaDB)   │  │              │  │   (Phase 4)      │      │     │
│  │  └──────────────┘  └──────────────┘  └──────────────────┘      │     │
│  └────────────────────────────────────────────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## LLM Provider: Groq

### Why Groq?

| Feature | Groq | OpenAI | Claude | Ollama (Local) |
|---------|------|--------|--------|----------------|
| **Speed** | ⚡ 10x faster | Moderate | Moderate | Slow |
| **Cost** | Free tier | $$$  | $$ | Free |
| **Code Quality** | Good (Llama 3.3) | Excellent | Excellent | Varies |
| **API** | OpenAI-compatible | Native | Different | Local |

### Groq Configuration

```env
# backend/.env
LLM_PROVIDER=groq
LLM_MODEL=llama-3.3-70b-versatile
GROQ_API_KEY=your_api_key_here
```

### Available Groq Models

| Model | Best For | Context Window |
|-------|----------|----------------|
| `llama-3.3-70b-versatile` | **Code generation** (recommended) | 128K |
| `llama-3.1-8b-instant` | Fast responses, simple tasks | 128K |
| `mixtral-8x7b-32768` | Long context, complex reasoning | 32K |
| `gemma2-9b-it` | Balanced performance | 8K |

### Get Your API Key
1. Go to https://console.groq.com/keys
2. Sign up (free)
3. Create an API key
4. Add to `backend/.env`

---

## Component Deep Dive

### 1. Why Each Component?

| Component | Role | Why We Need It |
|-----------|------|----------------|
| **Tree-sitter (AST)** | Parse code into syntax trees | LLMs generate text, not structure. AST validates syntax before saving |
| **LSP** | Go-to-definition, diagnostics, autocomplete | Provides IDE-level intelligence the LLM can query |
| **LLM** | Understands intent, generates code | Only component that understands "make a blue button" |
| **Vector DB** | Semantic code search | Find relevant code chunks for LLM context |
| **Diff Engine** | Apply changes surgically | Don't regenerate entire files; patch what changed |
| **Repository Map** | Index codebase structure | Like Aider: builds a map of functions, classes, imports |

### 2. The Pipeline (How They Work Together)

```
User Request: "Add dark mode toggle to Navbar"
         │
         ▼
┌─────────────────────────────────┐
│  1. CONTEXT GATHERING           │
│  - Repository Map: Find Navbar  │
│  - LSP: Get imports, deps       │
│  - Vector Search: Related code  │
└─────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  2. LLM GENERATION              │
│  - System prompt + context      │
│  - Architect model: plan change │
│  - Editor model: write code     │
└─────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  3. VALIDATION (AST + LSP)      │
│  - Parse with Tree-sitter       │
│  - Check for syntax errors      │
│  - LSP: Verify imports exist    │
│  - If errors → feedback to LLM  │
└─────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  4. APPLY CHANGES               │
│  - Generate unified diff        │
│  - Apply patch to file          │
│  - Git: Auto-commit if valid    │
└─────────────────────────────────┘
```

---

## Project Structure

```
coding_agent/
├── backend/
│   ├── main.py                 # FastAPI entry point
│   ├── requirements.txt
│   ├── .env.example
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py           # REST endpoints
│   │   └── websocket.py        # Real-time communication
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── ast_parser.py       # Tree-sitter integration
│   │   ├── lsp_client.py       # LSP communication (Phase 3)
│   │   ├── llm_orchestrator.py # Groq/OpenAI API calls
│   │   ├── diff_engine.py      # Code patching
│   │   ├── repo_mapper.py      # Codebase indexing (Phase 2)
│   │   └── context_manager.py  # Token budgeting (Phase 2)
│   │
│   ├── services/
│   │   ├── file_service.py     # File operations
│   │   ├── git_service.py      # Git integration (Phase 4)
│   │   └── vector_service.py   # Embedding + search (Phase 3)
│   │
│   ├── models/
│   │   ├── schemas.py          # Pydantic models
│   │   └── prompts.py          # System prompts
│   │
│   └── tests/
│       ├── test_ast_parser.py
│       ├── test_diff_engine.py
│       └── test_api.py
│
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   │
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   │
│   │   ├── components/
│   │   │   ├── Editor/
│   │   │   │   ├── MonacoEditor.jsx
│   │   │   │   └── MonacoEditor.css
│   │   │   ├── Chat/
│   │   │   │   ├── ChatWindow.jsx
│   │   │   │   └── ChatWindow.css
│   │   │   ├── FileTree/
│   │   │   │   └── FileExplorer.jsx    # (Phase 2)
│   │   │   └── Terminal/
│   │   │       └── TerminalPanel.jsx   # (Phase 4)
│   │   │
│   │   ├── hooks/
│   │   │   ├── useWebSocket.js
│   │   │   └── useLSP.js               # (Phase 3)
│   │   │
│   │   ├── services/
│   │   │   └── api.js
│   │   │
│   │   └── styles/
│   │       ├── index.css
│   │       └── App.css
│   │
│   └── public/
│
└── README.md
```

---

## Implementation Phases

### ✅ Phase 1: Core Foundation (COMPLETED)

| Component | Status | Description |
|-----------|--------|-------------|
| Project Structure | ✅ Done | Backend + Frontend folders |
| `ast_parser.py` | ✅ Done | Tree-sitter for Python/JS |
| `llm_orchestrator.py` | ✅ Done | Groq integration with streaming |
| `diff_engine.py` | ✅ Done | Unified diff + SEARCH/REPLACE |
| FastAPI Routes | ✅ Done | `/generate`, `/validate`, `/chat` |
| WebSocket API | ✅ Done | Streaming responses |
| Monaco Editor | ✅ Done | Custom dark theme |
| Chat Interface | ✅ Done | Code generation UI |

### 🔄 Phase 2: Repository Intelligence (Next)

| Component | Status | Description |
|-----------|--------|-------------|
| `repo_mapper.py` | ⏳ Pending | Index functions, classes, imports |
| `context_manager.py` | ⏳ Pending | Token budgeting for LLM context |
| File Explorer UI | ⏳ Pending | Browse project files |
| Multi-file editing | ⏳ Pending | Edit multiple files per request |

### 🔮 Phase 3: LSP + Intelligence

| Component | Status | Description |
|-----------|--------|-------------|
| `lsp_client.py` | ⏳ Pending | Language server communication |
| Go-to-definition | ⏳ Pending | Jump to symbol definitions |
| Diagnostics | ⏳ Pending | Real-time error detection |
| Vector search | ⏳ Pending | Semantic code search with ChromaDB |

### 🚀 Phase 4: Polish + Git

| Component | Status | Description |
|-----------|--------|-------------|
| Git integration | ⏳ Pending | Auto-commit changes |
| File watching | ⏳ Pending | Detect external changes |
| Terminal panel | ⏳ Pending | Run commands |
| Error retry logic | ⏳ Pending | Graceful failure handling |

---

## Technology Choices & Analysis

| Choice | Rationale | Risk/Alternative |
|--------|-----------|------------------|
| **Tree-sitter** (not Babel) | Multi-language, Python bindings | Babel is JS-only |
| **Groq** (not OpenAI) | 10x faster, free tier | Can switch to OpenAI easily |
| **multilspy** for LSP | Python wrapper, easy integration | Less mature; may need fallback |
| **Architect/Editor pattern** | Proven (Aider), separates planning from coding | 2 LLM calls per change |
| **Monaco Editor** | VS Code compatibility, native LSP | Heavier bundle (~3MB) |
| **ChromaDB** for vectors | Simple, local, Python-native | For prod: Pinecone/Weaviate |

> ⚠️ **LSP is the hardest part**. Language servers are external processes communicating via JSON-RPC. Start with AST-only validation, add LSP incrementally.

---

## API Reference

### REST Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `GET /` | GET | Health check |
| `GET /health` | GET | Detailed health with LLM info |
| `POST /api/generate` | POST | Generate code with LLM + validate |
| `POST /api/validate` | POST | Validate code syntax with AST |
| `POST /api/chat` | POST | General coding chat |
| `GET /api/models` | GET | List available LLM models |

### WebSocket Endpoints

| Endpoint | Description |
|----------|-------------|
| `ws://localhost:8000/ws/chat` | Streaming chat responses |

### Request/Response Examples

#### Generate Code
```json
// POST /api/generate
{
  "prompt": "Create a function to calculate factorial",
  "language": "python",
  "context": "# This is a math utilities file"
}

// Response
{
  "code": "def factorial(n: int) -> int:\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)",
  "language": "python",
  "is_valid": true,
  "errors": [],
  "explanation": null
}
```

#### Validate Code
```json
// POST /api/validate
{
  "code": "def broken(\n    print('test')",
  "language": "python"
}

// Response
{
  "is_valid": false,
  "errors": ["Syntax error at line 1, column 0: near 'def broken('"],
  "functions": [],
  "imports": []
}
```

---

## Dependencies

### Backend (Python)
```
fastapi>=0.109.0
uvicorn[standard]>=0.27.0
python-multipart>=0.0.6
websockets>=12.0
openai>=1.12.0
groq>=0.4.0
tree-sitter>=0.21.0
tree-sitter-python>=0.21.0
tree-sitter-javascript>=0.21.0
chromadb>=0.4.22
gitpython>=3.1.41
pydantic>=2.5.0
python-dotenv>=1.0.0
httpx>=0.26.0
```

### Frontend (JavaScript)
```
react
react-dom
@monaco-editor/react
axios
lucide-react
```

---

## Quick Start

### 1. Get Groq API Key
```
https://console.groq.com/keys
```

### 2. Backend Setup
```powershell
cd coding_agent/backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Edit .env with your GROQ_API_KEY
python main.py
```

### 3. Frontend Setup
```powershell
cd coding_agent/frontend
npm install
npm run dev
```

### 4. Open Browser
```
http://localhost:5173
```

---

## Verification Checklist

### Automated Tests
```bash
cd backend
pytest tests/test_ast_parser.py -v
pytest tests/test_diff_engine.py -v
pytest tests/test_api.py -v
```

### Manual Tests
- [ ] Backend starts without errors
- [ ] Frontend loads Monaco editor
- [ ] Chat sends messages successfully
- [ ] Code generation returns valid code
- [ ] AST validation catches syntax errors
- [ ] Self-healing loop fixes LLM mistakes

---

*Generated by Antigravity AI Coding Agent • January 2026*
