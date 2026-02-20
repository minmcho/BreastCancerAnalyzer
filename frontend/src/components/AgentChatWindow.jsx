import React, { useState, useRef, useEffect, useCallback } from 'react'
import { Send, Bot, User, Wrench, AlertCircle, ChevronDown, ChevronUp, Loader2 } from 'lucide-react'
import { analyzeWithAgent } from '../services/api.js'

function ToolCard({ name, input }) {
  const [expanded, setExpanded] = useState(false)
  return (
    <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 text-xs my-2">
      <button
        className="flex items-center gap-2 w-full text-left"
        onClick={() => setExpanded((p) => !p)}
      >
        <Wrench className="w-3.5 h-3.5 text-amber-600 flex-shrink-0" />
        <span className="font-semibold text-amber-800 flex-1">Tool: {name}</span>
        {expanded ? (
          <ChevronUp className="w-3.5 h-3.5 text-amber-500" />
        ) : (
          <ChevronDown className="w-3.5 h-3.5 text-amber-500" />
        )}
      </button>
      {expanded && input && (
        <pre className="mt-2 text-amber-700 bg-amber-100 rounded p-2 overflow-x-auto whitespace-pre-wrap break-words">
          {typeof input === 'string' ? input : JSON.stringify(input, null, 2)}
        </pre>
      )}
    </div>
  )
}

function TypingIndicator() {
  return (
    <div className="flex items-center gap-1 px-3 py-2">
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          className="w-2 h-2 bg-indigo-400 rounded-full typing-dot"
          style={{ animationDelay: `${i * 0.2}s` }}
        />
      ))}
    </div>
  )
}

function Message({ msg }) {
  const isUser = msg.role === 'user'

  return (
    <div className={`flex gap-3 message-enter ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      {/* Avatar */}
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isUser ? 'bg-indigo-600' : 'bg-white border-2 border-indigo-200'
      }`}>
        {isUser ? <User className="w-4 h-4 text-white" /> : <Bot className="w-4 h-4 text-indigo-600" />}
      </div>

      {/* Bubble */}
      <div className={`max-w-[75%] ${isUser ? 'items-end' : 'items-start'} flex flex-col gap-1`}>
        <div className={`rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? 'bg-indigo-600 text-white rounded-tr-sm'
            : 'bg-white border border-gray-200 text-gray-800 rounded-tl-sm shadow-sm'
        }`}>
          {typeof msg.content === 'string' ? (
            <p className="whitespace-pre-wrap">{msg.content}</p>
          ) : (
            <div>
              {msg.content.map((item, i) => {
                if (item.type === 'text') {
                  return <p key={i} className="whitespace-pre-wrap">{item.text}</p>
                }
                if (item.type === 'tool_use') {
                  return <ToolCard key={i} name={item.name} input={item.input} />
                }
                return null
              })}
            </div>
          )}
        </div>
        {msg.timestamp && (
          <span className="text-xs text-gray-400 px-1">
            {new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </span>
        )}
      </div>
    </div>
  )
}

export default function AgentChatWindow({ agentType, agentName, agentDescription, agentIcon: AgentIcon, selectedProduct }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const messagesEndRef = useRef(null)
  const textareaRef = useRef(null)
  const abortRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => { scrollToBottom() }, [messages])

  const sendMessage = useCallback(async (queryText) => {
    const query = (queryText || input).trim()
    if (!query || isLoading) return

    setInput('')
    setError(null)

    const userMsg = {
      role: 'user',
      content: query,
      timestamp: new Date().toISOString(),
    }
    setMessages((prev) => [...prev, userMsg])
    setIsLoading(true)

    // Placeholder for streaming AI message
    const aiMsgId = Date.now()
    setMessages((prev) => [
      ...prev,
      { id: aiMsgId, role: 'assistant', content: [], timestamp: new Date().toISOString(), streaming: true },
    ])

    try {
      const context = selectedProduct
        ? `Product context: ${selectedProduct.name} (${selectedProduct.category}, ${selectedProduct.stage}). ${selectedProduct.description || ''}`
        : ''

      const response = await analyzeWithAgent(
        agentType,
        query,
        context,
        selectedProduct?.id || null
      )

      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''
      let currentText = ''
      let contentParts = []

      const updateMessage = (parts) => {
        setMessages((prev) =>
          prev.map((m) =>
            m.id === aiMsgId
              ? { ...m, content: [...parts], streaming: true }
              : m
          )
        )
      }

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop()

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const rawData = line.slice(6).trim()
            if (!rawData || rawData === '[DONE]') continue
            try {
              const data = JSON.parse(rawData)
              if (data.type === 'text') {
                currentText += data.content
                contentParts = contentParts.filter((p) => p.type !== '_currentText')
                contentParts = [
                  ...contentParts.filter((p) => p.type === 'tool_use'),
                  { type: 'text', text: currentText, _order: Date.now() },
                ]
                // Rebuild ordered parts keeping original order
                updateMessage(contentParts)
              } else if (data.type === 'tool_use') {
                if (currentText) {
                  contentParts.push({ type: 'text', text: currentText })
                  currentText = ''
                }
                contentParts.push({ type: 'tool_use', name: data.name, input: data.input })
                updateMessage(contentParts)
              } else if (data.type === 'done') {
                if (currentText && !contentParts.some((p) => p.type === 'text' && p.text === currentText)) {
                  contentParts.push({ type: 'text', text: currentText })
                }
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === aiMsgId
                      ? { ...m, content: contentParts.length ? contentParts : [{ type: 'text', text: currentText || 'Analysis complete.' }], streaming: false }
                      : m
                  )
                )
              } else if (data.type === 'error') {
                throw new Error(data.message || 'Agent error')
              }
            } catch (parseErr) {
              // Silently ignore parse errors for incomplete chunks
            }
          }
        }
      }

      // Finalize message if done event wasn't received
      setMessages((prev) =>
        prev.map((m) =>
          m.id === aiMsgId
            ? {
                ...m,
                content: contentParts.length
                  ? contentParts
                  : [{ type: 'text', text: currentText || 'Analysis complete.' }],
                streaming: false,
              }
            : m
        )
      )
    } catch (err) {
      setError(err.message || 'Failed to get response from agent')
      setMessages((prev) => prev.filter((m) => m.id !== aiMsgId))
    } finally {
      setIsLoading(false)
    }
  }, [input, isLoading, agentType, selectedProduct])

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const handleQuickPrompt = (prompt) => {
    setInput(prompt)
    setTimeout(() => textareaRef.current?.focus(), 0)
  }

  return (
    <div className="flex flex-col h-full bg-gray-50 rounded-xl overflow-hidden border border-gray-200">
      {/* Agent Header */}
      <div className="bg-white border-b border-gray-200 px-4 py-3 flex items-center gap-3 flex-shrink-0">
        <div className="w-9 h-9 rounded-lg bg-indigo-100 flex items-center justify-center flex-shrink-0">
          {AgentIcon ? (
            <AgentIcon className="w-5 h-5 text-indigo-600" />
          ) : (
            <Bot className="w-5 h-5 text-indigo-600" />
          )}
        </div>
        <div className="min-w-0 flex-1">
          <h3 className="text-sm font-semibold text-gray-900">{agentName}</h3>
          {agentDescription && (
            <p className="text-xs text-gray-500 truncate">{agentDescription}</p>
          )}
        </div>
        {selectedProduct && (
          <div className="flex-shrink-0 flex items-center gap-1.5 bg-indigo-50 px-2.5 py-1 rounded-full border border-indigo-200">
            <div className="w-2 h-2 bg-indigo-500 rounded-full animate-pulse" />
            <span className="text-xs text-indigo-700 font-medium truncate max-w-[120px]">
              {selectedProduct.name}
            </span>
          </div>
        )}
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 && (
          <div className="flex flex-col items-center justify-center h-full text-center py-12">
            <div className="w-16 h-16 rounded-2xl bg-indigo-100 flex items-center justify-center mb-4">
              {AgentIcon ? (
                <AgentIcon className="w-8 h-8 text-indigo-600" />
              ) : (
                <Bot className="w-8 h-8 text-indigo-600" />
              )}
            </div>
            <h3 className="text-base font-semibold text-gray-900 mb-1">{agentName}</h3>
            <p className="text-sm text-gray-500 max-w-sm">{agentDescription || 'Ask me anything about your healthcare products.'}</p>
          </div>
        )}

        {messages.map((msg, idx) => (
          <div key={msg.id || idx}>
            {msg.streaming && msg.content.length === 0 ? (
              <div className="flex gap-3">
                <div className="w-8 h-8 rounded-full bg-white border-2 border-indigo-200 flex items-center justify-center flex-shrink-0">
                  <Bot className="w-4 h-4 text-indigo-600" />
                </div>
                <div className="bg-white border border-gray-200 rounded-2xl rounded-tl-sm shadow-sm px-4 py-3">
                  <TypingIndicator />
                </div>
              </div>
            ) : (
              <Message msg={msg} />
            )}
          </div>
        ))}

        {error && (
          <div className="flex items-start gap-2 bg-red-50 border border-red-200 rounded-lg p-3 text-sm text-red-700">
            <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5" />
            <div>
              <p className="font-medium">Error</p>
              <p className="text-xs mt-0.5">{error}</p>
              <button
                className="text-xs text-red-600 underline mt-1 hover:no-underline"
                onClick={() => setError(null)}
              >
                Dismiss
              </button>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="flex-shrink-0 bg-white border-t border-gray-200 p-3">
        <div className="flex gap-2 items-end">
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={`Ask ${agentName}...`}
            rows={1}
            disabled={isLoading}
            className="flex-1 input resize-none min-h-[40px] max-h-32 disabled:opacity-50 disabled:cursor-not-allowed"
            style={{ height: 'auto' }}
            onInput={(e) => {
              e.target.style.height = 'auto'
              e.target.style.height = Math.min(e.target.scrollHeight, 128) + 'px'
            }}
          />
          <button
            onClick={() => sendMessage()}
            disabled={!input.trim() || isLoading}
            className="btn-primary flex-shrink-0 !px-3 !py-2.5 flex items-center gap-2"
          >
            {isLoading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Send className="w-4 h-4" />
            )}
            <span className="hidden sm:inline">{isLoading ? 'Analyzing' : 'Send'}</span>
          </button>
        </div>
        <p className="text-xs text-gray-400 mt-2 px-1">Press Enter to send, Shift+Enter for new line</p>
      </div>
    </div>
  )
}

