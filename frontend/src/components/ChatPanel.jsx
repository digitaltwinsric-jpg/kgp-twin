import React, { useState, useRef, useEffect } from 'react'

const API_URL = 'http://localhost:8000/api/ai/ask'

const SUGGESTIONS = [
  'Why is TechHall consuming so much power?',
  'What is the current flood risk?',
  'Show me energy usage for all buildings',
  'Should I evacuate Building_A?',
  'What alerts are active right now?',
]

export default function ChatPanel() {
  const [isOpen, setIsOpen] = useState(false)
  const [messages, setMessages] = useState([
    { role: 'assistant', text: 'KGP-Twin AI Assistant ready. Ask me about energy, flood risk, or building status.' }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = async (text) => {
    const question = text || input.trim()
    if (!question || loading) return

    setInput('')
    setMessages(prev => [...prev, { role: 'user', text: question }])
    setLoading(true)

    try {
      const res = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question })
      })
      const data = await res.json()

      if (res.ok) {
        setMessages(prev => [...prev, {
          role: 'assistant',
          text: data.answer,
          tools: data.tools_used || []
        }])
      } else {
        setMessages(prev => [...prev, {
          role: 'assistant',
          text: `Error: ${data.detail || 'Unknown error'}`
        }])
      }
    } catch (err) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        text: `Connection error: ${err.message}. Is the backend running?`
      }])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <>
      {/* Toggle button - fixed bottom right */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className={`fixed bottom-12 right-6 z-50 w-14 h-14 rounded-full flex items-center justify-center transition-all duration-300 shadow-lg ${
          isOpen
            ? 'bg-cyber-red/80 hover:bg-cyber-red'
            : 'bg-gradient-to-br from-cyber-blue to-cyber-purple hover:shadow-[0_0_20px_rgba(0,212,255,0.4)]'
        }`}
      >
        <span className="text-2xl">{isOpen ? '✕' : '🤖'}</span>
      </button>

      {/* Chat panel */}
      {isOpen && (
        <div className="fixed bottom-28 right-6 z-50 w-96 h-[500px] sidebar-glass rounded-xl flex flex-col overflow-hidden border border-cyber-border shadow-[0_0_30px_rgba(0,212,255,0.15)]">

          {/* Header */}
          <div className="p-3 border-b border-cyber-border bg-cyber-dark/50">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-cyber-green animate-pulse"></div>
                <span className="text-sm font-semibold text-cyber-blue">KGP-Twin AI Assistant</span>
              </div>
              <span className="text-xs text-gray-500">RAG + OpenAI</span>
            </div>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-3 space-y-3">
            {messages.map((msg, i) => (
              <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                <div className={`max-w-[85%] rounded-lg px-3 py-2 text-sm ${
                  msg.role === 'user'
                    ? 'bg-cyber-blue/20 border border-cyber-blue/30 text-gray-200'
                    : 'bg-cyber-dark border border-cyber-border text-gray-300'
                }`}>
                  <div className="whitespace-pre-wrap">{msg.text}</div>
                  {msg.tools && msg.tools.length > 0 && (
                    <div className="mt-1 text-xs text-cyber-purple">
                      Tools: {msg.tools.join(', ')}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex justify-start">
                <div className="bg-cyber-dark border border-cyber-border rounded-lg px-3 py-2 text-sm text-gray-400">
                  <span className="animate-pulse">Analyzing sensor data...</span>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Suggestions */}
          {messages.length <= 1 && (
            <div className="px-3 pb-2 flex flex-wrap gap-1">
              {SUGGESTIONS.map((s, i) => (
                <button
                  key={i}
                  onClick={() => sendMessage(s)}
                  className="text-xs px-2 py-1 rounded bg-cyber-dark border border-cyber-border text-gray-400 hover:text-cyber-blue hover:border-cyber-blue/50 transition-colors"
                >
                  {s}
                </button>
              ))}
            </div>
          )}

          {/* Input */}
          <div className="p-3 border-t border-cyber-border">
            <div className="flex gap-2">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask about energy, floods, buildings..."
                disabled={loading}
                className="flex-1 bg-cyber-dark border border-cyber-border rounded-lg px-3 py-2 text-sm text-gray-200 placeholder-gray-500 focus:outline-none focus:border-cyber-blue/50 disabled:opacity-50"
              />
              <button
                onClick={() => sendMessage()}
                disabled={loading || !input.trim()}
                className="px-3 py-2 bg-cyber-blue/20 border border-cyber-blue/30 rounded-lg text-cyber-blue text-sm font-medium hover:bg-cyber-blue/30 disabled:opacity-30 transition-colors"
              >
                Send
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
