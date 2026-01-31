/**
 * Monaco Editor Component
 * Full-featured code editor with syntax highlighting
 */

import { useRef, useEffect } from 'react'
import Editor from '@monaco-editor/react'
import './MonacoEditor.css'

const languageMap = {
    python: 'python',
    javascript: 'javascript',
    typescript: 'typescript',
    js: 'javascript',
    ts: 'typescript'
}

function MonacoEditor({ code, language, onChange, onValidation }) {
    const editorRef = useRef(null)

    // Handle editor mount
    const handleEditorMount = (editor, monaco) => {
        editorRef.current = editor

        // Custom theme
        monaco.editor.defineTheme('agent-dark', {
            base: 'vs-dark',
            inherit: true,
            rules: [
                { token: 'comment', foreground: '6A737D', fontStyle: 'italic' },
                { token: 'keyword', foreground: 'FF79C6' },
                { token: 'string', foreground: 'F1FA8C' },
                { token: 'number', foreground: 'BD93F9' },
                { token: 'function', foreground: '50FA7B' },
            ],
            colors: {
                'editor.background': '#0f172a',
                'editor.foreground': '#f8fafc',
                'editor.lineHighlightBackground': '#1e293b',
                'editor.selectionBackground': '#334155',
                'editorCursor.foreground': '#38bdf8',
                'editorLineNumber.foreground': '#64748b',
                'editorLineNumber.activeForeground': '#94a3b8',
            }
        })
        monaco.editor.setTheme('agent-dark')
    }

    // Validate code on change
    useEffect(() => {
        if (!code) return

        const validateCode = async () => {
            try {
                const response = await fetch('/api/validate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ code, language })
                })
                const result = await response.json()
                onValidation?.(result)
            } catch (err) {
                // Silently fail if backend not available
            }
        }

        // Debounce validation
        const timer = setTimeout(validateCode, 500)
        return () => clearTimeout(timer)
    }, [code, language])

    return (
        <div className="monaco-wrapper">
            <Editor
                height="100%"
                language={languageMap[language] || 'python'}
                value={code}
                onChange={onChange}
                onMount={handleEditorMount}
                options={{
                    fontSize: 14,
                    fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
                    fontLigatures: true,
                    minimap: { enabled: false },
                    scrollBeyondLastLine: false,
                    wordWrap: 'on',
                    automaticLayout: true,
                    padding: { top: 16, bottom: 16 },
                    lineNumbers: 'on',
                    renderLineHighlight: 'line',
                    cursorBlinking: 'smooth',
                    cursorSmoothCaretAnimation: 'on',
                    smoothScrolling: true,
                    tabSize: 4,
                    insertSpaces: true,
                    bracketPairColorization: { enabled: true },
                }}
                loading={
                    <div className="editor-loading">
                        <div className="loading-spinner"></div>
                        <span>Loading editor...</span>
                    </div>
                }
            />
        </div>
    )
}

export default MonacoEditor
