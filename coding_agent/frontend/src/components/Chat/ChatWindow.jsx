/**
 * Chat Window Component
 * AI conversation interface with streaming support
 */

import { useState, useRef, useEffect } from 'react'
import { Send, Bot, User, Sparkles, Code, Copy, Check } from 'lucide-react'
import './ChatWindow.css'

function ChatWindow({ currentCode, language, onCodeUpdate }) {
    const [messages, setMessages] = useState([
        {
            role: 'assistant',
            content: "👋 Hi! I'm your AI coding assistant. I can help you:\n\n• Generate code from descriptions\n• Fix bugs and errors\n• Explain code concepts\n• Refactor and improve code\n\nWhat would you like to build today?"
        }
    ])
    const [input, setInput] = useState('')
    const [isLoading, setIsLoading] = useState(false)
    const [copiedIndex, setCopiedIndex] = useState(null)
    const messagesEndRef = useRef(null)
    const inputRef = useRef(null)

    // Auto-scroll to bottom
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }, [messages])

    // Handle send message
    const handleSend = async () => {
        if (!input.trim() || isLoading) return

        const userMessage = input.trim()
        setInput('')
        setIsLoading(true)

        // Add user message
        setMessages(prev => [...prev, { role: 'user', content: userMessage }])

        try {
            // Check if this is a code generation request
            const isCodeRequest = /generate|create|write|build|make|add|implement/i.test(userMessage)

            if (isCodeRequest) {
                // Use code generation endpoint
                const response = await fetch('/api/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        prompt: userMessage,
                        language: language,
                        context: currentCode
                    })
                })

                const data = await response.json()

                if (data.code) {
                    // Update the editor with generated code
                    onCodeUpdate(data.code)

                    // Show response with code
                    const statusMsg = data.is_valid
                        ? '✅ Code generated and validated successfully!'
                        : '⚠️ Code generated with some issues. Check the editor for details.'

                    setMessages(prev => [...prev, {
                        role: 'assistant',
                        content: statusMsg,
                        code: data.code,
                        language: language
                    }])
                }
            } else {
                // Use chat endpoint for general questions
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ content: userMessage })
                })

                const data = await response.json()
                setMessages(prev => [...prev, { role: 'assistant', content: data.response }])
            }
        } catch (error) {
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: `❌ Error: ${error.message || 'Failed to connect to the backend. Make sure the server is running.'}`
            }])
        } finally {
            setIsLoading(false)
            inputRef.current?.focus()
        }
    }

    // Handle Enter key
    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSend()
        }
    }

    // Copy code to clipboard
    const handleCopy = async (code, index) => {
        await navigator.clipboard.writeText(code)
        setCopiedIndex(index)
        setTimeout(() => setCopiedIndex(null), 2000)
    }

    // Apply code to editor
    const handleApplyCode = (code) => {
        onCodeUpdate(code)
    }

    return (
        <div className="chat-window">
            {/* Chat Header */}
            <div className="chat-header">
                <Bot size={18} />
                <span>AI Assistant</span>
                <Sparkles size={14} className="sparkle" />
            </div>

            {/* Messages */}
            <div className="chat-messages">
                {messages.map((msg, index) => (
                    <div key={index} className={`message ${msg.role}`}>
                        <div className="message-avatar">
                            {msg.role === 'assistant' ? <Bot size={18} /> : <User size={18} />}
                        </div>
                        <div className="message-content">
                            <div className="message-text">{msg.content}</div>

                            {/* Code Block */}
                            {msg.code && (
                                <div className="message-code">
                                    <div className="code-header">
                                        <Code size={14} />
                                        <span>{msg.language}</span>
                                        <div className="code-actions">
                                            <button
                                                className="code-btn"
                                                onClick={() => handleCopy(msg.code, index)}
                                            >
                                                {copiedIndex === index ? <Check size={14} /> : <Copy size={14} />}
                                            </button>
                                            <button
                                                className="code-btn apply"
                                                onClick={() => handleApplyCode(msg.code)}
                                            >
                                                Apply
                                            </button>
                                        </div>
                                    </div>
                                    <pre><code>{msg.code}</code></pre>
                                </div>
                            )}
                        </div>
                    </div>
                ))}

                {/* Loading Indicator */}
                {isLoading && (
                    <div className="message assistant">
                        <div className="message-avatar">
                            <Bot size={18} />
                        </div>
                        <div className="message-content">
                            <div className="typing-indicator">
                                <span></span>
                                <span></span>
                                <span></span>
                            </div>
                        </div>
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="chat-input-area">
                <textarea
                    ref={inputRef}
                    className="chat-input"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask me to write code, explain concepts, or fix bugs..."
                    rows={1}
                    disabled={isLoading}
                />
                <button
                    className="send-btn"
                    onClick={handleSend}
                    disabled={!input.trim() || isLoading}
                >
                    <Send size={18} />
                </button>
            </div>
        </div>
    )
}

export default ChatWindow
