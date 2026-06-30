import { useState, useRef, useEffect } from 'react'
import { useChatHistory, useSendMessage } from '../hooks/useData'

const SUGGESTIONS = [
  'How much did I spend on food this month?',
  'What are my biggest expenses?',
  'Explain my anomalous transactions',
  'Am I on track with my budget?',
  'Which subscriptions am I paying for?',
]

export default function Chat() {
  const { data: history, isLoading } = useChatHistory()
  const sendMessage = useSendMessage()
  const [input, setInput] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [history, sendMessage.isPending])

  async function handleSend() {
    const content = input.trim()
    if (!content || sendMessage.isPending) return
    setInput('')
    await sendMessage.mutateAsync(content)
  }

  const messages = history ?? []

  return (
    <div className="flex flex-col h-[calc(100vh-64px)]">
      {/* Header */}
      <div className="p-4 border-b border-gray-100 bg-white flex items-center gap-3">
        <div className="w-9 h-9 bg-blue-600 rounded-full flex items-center justify-center text-white text-sm">🤖</div>
        <div>
          <p className="text-sm font-medium">AI Finance Advisor</p>
          <p className="text-xs text-gray-400">Powered by Claude · Grounded in your real transactions</p>
        </div>
        <span className="ml-auto text-xs bg-purple-100 text-purple-700 px-2 py-1 rounded-full">RAG active</span>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {isLoading && <div className="text-center text-gray-400 text-sm py-4">Loading conversation...</div>}

        {messages.length === 0 && !isLoading && (
          <div className="flex justify-start">
            <div className="max-w-lg bg-white border border-gray-100 rounded-2xl rounded-bl-sm px-4 py-3 text-sm text-gray-700">
              Hi! I'm your personal finance advisor. I have full context of all your uploaded transactions.
              Ask me anything — spending patterns, anomalies, budget advice, or specific merchants.
            </div>
          </div>
        )}

        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-lg px-4 py-3 text-sm rounded-2xl whitespace-pre-wrap
              ${msg.role === 'user'
                ? 'bg-blue-600 text-white rounded-br-sm'
                : 'bg-white border border-gray-100 text-gray-700 rounded-bl-sm'
              }`}>
              {msg.content}
            </div>
          </div>
        ))}

        {sendMessage.isPending && (
          <div className="flex justify-start">
            <div className="bg-white border border-gray-100 rounded-2xl rounded-bl-sm px-4 py-3 text-sm text-gray-400 italic">
              Searching your transactions...
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Suggestions */}
      {messages.length === 0 && (
        <div className="px-4 pb-2 flex flex-wrap gap-2">
          {SUGGESTIONS.map(s => (
            <button key={s} onClick={() => { setInput(s); }}
              className="text-xs border border-gray-200 rounded-full px-3 py-1.5 hover:bg-blue-50 hover:border-blue-200 hover:text-blue-700 transition-all text-gray-600">
              {s}
            </button>
          ))}
        </div>
      )}

      {/* Input */}
      <div className="p-4 border-t border-gray-100 bg-white flex gap-3">
        <textarea value={input} onChange={e => setInput(e.target.value)}
          onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend() } }}
          placeholder="Ask about your finances..."
          rows={1}
          className="flex-1 border border-gray-200 rounded-xl px-4 py-2.5 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button onClick={handleSend} disabled={sendMessage.isPending || !input.trim()}
          className="bg-blue-600 text-white px-4 py-2 rounded-xl text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed">
          Send
        </button>
      </div>
    </div>
  )
}
