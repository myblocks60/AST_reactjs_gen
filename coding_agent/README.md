# AI Coding Agent 🤖

A full-stack AI-powered coding assistant combining:
- **LLM** (Groq/OpenAI) for intelligent code generation
- **AST** (Tree-sitter) for syntax validation
- **Real-time validation** with self-healing code loops

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                         │
│  ┌─────────────────┐    ┌─────────────────────────────┐     │
│  │  Monaco Editor  │    │      Chat Interface         │     │
│  │  (Code + Theme) │    │  (AI Conversation + Stream) │     │
│  └─────────────────┘    └─────────────────────────────┘     │
└───────────────────────────┬─────────────────────────────────┘
                            │ REST + WebSocket
┌───────────────────────────▼─────────────────────────────────┐
│                     Backend (FastAPI)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ LLM Orchestr │  │  AST Parser  │  │ Diff Engine  │       │
│  │ (Groq/OpenAI)│  │ (Tree-sitter)│  │ (Patching)   │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Groq API Key (free at https://console.groq.com/keys)

### 1. Clone and Setup

```bash
cd coding_agent
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure API key
copy .env.example .env
# Edit .env and add your GROQ_API_KEY

# Start server
python main.py
```

Backend runs at: http://localhost:8000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend runs at: http://localhost:5173

## 📁 Project Structure

```
coding_agent/
├── backend/
│   ├── main.py               # FastAPI entry point
│   ├── api/
│   │   ├── routes.py         # REST endpoints
│   │   └── websocket.py      # Real-time streaming
│   ├── core/
│   │   ├── llm_orchestrator.py   # Groq/OpenAI integration
│   │   ├── ast_parser.py         # Tree-sitter validation
│   │   └── diff_engine.py        # Code patching
│   └── requirements.txt
│
└── frontend/
    ├── src/
    │   ├── App.jsx
    │   ├── components/
    │   │   ├── Editor/MonacoEditor.jsx
    │   │   └── Chat/ChatWindow.jsx
    │   └── styles/
    └── package.json
```

## ✨ Features

### Phase 1 (Current)
- [x] Monaco code editor with custom dark theme
- [x] Groq LLM integration (fast, free tier)
- [x] Tree-sitter AST parsing (Python, JavaScript)
- [x] Real-time syntax validation
- [x] Self-healing code generation loop
- [x] Chat interface with streaming

### Phase 2 (Coming Soon)
- [ ] Repository mapping (like Aider)
- [ ] Multi-file editing
- [ ] SEARCH/REPLACE diff format

### Phase 3 (Planned)
- [ ] LSP integration (go-to-definition, diagnostics)
- [ ] Vector search for context
- [ ] Git auto-commit

## 🔧 Configuration

Edit `backend/.env`:

```env
# LLM Provider: "groq" or "openai"
LLM_PROVIDER=groq

# Model to use
LLM_MODEL=llama-3.3-70b-versatile

# API Keys
GROQ_API_KEY=your_key_here
```

### Available Groq Models
- `llama-3.3-70b-versatile` (Best for code)
- `llama-3.1-8b-instant` (Faster, lighter)
- `mixtral-8x7b-32768` (Good for long context)

## 📝 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/generate` | POST | Generate code with LLM + AST validation |
| `/api/validate` | POST | Validate code syntax |
| `/api/chat` | POST | General coding chat |
| `/api/models` | GET | List available models |
| `/ws/chat` | WebSocket | Streaming chat responses |

## 🛠️ Development

### Run Tests
```bash
cd backend
pytest tests/ -v
```

### AST Parser Demo
```bash
cd backend
python core/ast_parser.py
```

## 📜 License

MIT
