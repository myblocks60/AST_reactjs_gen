/**
 * AI Coding Agent - Main Application
 * Layout: Monaco Editor (left) + Chat Panel (right)
 */

import { useState, useEffect } from 'react'
import MonacoEditor from './components/Editor/MonacoEditor'
import ChatWindow from './components/Chat/ChatWindow'
import { Bot, Code2, Settings, Zap } from 'lucide-react'
import './styles/App.css'

function App() {
    const [code, setCode] = useState(`# Welcome to AI Coding Agent!
# Start typing or ask the AI to generate code.

def hello_world():
    """A simple hello world function."""
    print("Hello, World!")

if __name__ == "__main__":
    hello_world()
`)
    const [language, setLanguage] = useState('python')
    const [isConnected, setIsConnected] = useState(false)
    const [validationResult, setValidationResult] = useState(null)

    // Check backend connection
    useEffect(() => {
        fetch('/api/health')
            .then(res => res.json())
            .then(() => setIsConnected(true))
            .catch(() => setIsConnected(false))
    }, [])

    // Handle code updates from AI
    const handleCodeUpdate = (newCode) => {
        setCode(newCode)
    }

    // Handle language change
    const handleLanguageChange = (newLang) => {
        setLanguage(newLang)
    }

    return (
        <div className="app">
            {/* Header */}
            <header className="app-header">
                <div className="header-left">
                    <div className="logo">
                        <Bot size={24} />
                        <span>AI Coding Agent</span>
                    </div>
                    <div className="header-badge">
                        <Zap size={14} />
                        <span>Powered by Groq</span>
                    </div>
                </div>

                <div className="header-center">
                    <select
                        className="language-select"
                        value={language}
                        onChange={(e) => handleLanguageChange(e.target.value)}
                    >
                        <option value="python">Python</option>
                        <option value="javascript">JavaScript</option>
                        <option value="typescript">TypeScript</option>
                    </select>
                </div>

                <div className="header-right">
                    <div className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}>
                        <span className="status-dot"></span>
                        <span>{isConnected ? 'Connected' : 'Disconnected'}</span>
                    </div>
                    <button className="btn btn-ghost">
                        <Settings size={18} />
                    </button>
                </div>
            </header>

            {/* Main Content */}
            <main className="app-main">
                {/* Editor Panel */}
                <section className="editor-panel glass-card">
                    <div className="panel-header">
                        <Code2 size={18} />
                        <span>Editor</span>
                        {validationResult && (
                            <span className={`validation-badge ${validationResult.is_valid ? 'valid' : 'invalid'}`}>
                                {validationResult.is_valid ? '✓ Valid' : '✗ Errors'}
                            </span>
                        )}
                    </div>
                    <MonacoEditor
                        code={code}
                        language={language}
                        onChange={setCode}
                        onValidation={setValidationResult}
                    />
                </section>

                {/* Chat Panel */}
                <section className="chat-panel glass-card">
                    <ChatWindow
                        currentCode={code}
                        language={language}
                        onCodeUpdate={handleCodeUpdate}
                    />
                </section>
            </main>
        </div>
    )
}

export default App
