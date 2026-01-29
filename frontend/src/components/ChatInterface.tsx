import { useState, useEffect, useRef } from 'react'

interface ChatInterfaceProps {
  sessionId: string
  onSessionRefresh: () => void
}

interface Message {
  sender: 'user' | 'ai'
  text: string
}

const ChatInterface = ({ sessionId, onSessionRefresh }: ChatInterfaceProps) => {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement | null>(null)

  const sendMessage = async () => {
    if (!input.trim()) return

    const userMsg: Message = { sender: 'user', text: input }
    setMessages((prev) => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      // Send message to backend
      const res = await fetch('http://127.0.0.1:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message: userMsg.text,
          model: 'llama', // you can change to "tf" if using TensorFlow model
        }),
      })

      if (!res.ok) {
        throw new Error(`Server error: ${res.status}`)
      }

      const data = await res.json()
      const aiMsg: Message = { sender: 'ai', text: data.answer }
      setMessages((prev) => [...prev, aiMsg])
    } catch (err) {
      console.error(err)
      alert(
        'Failed to get AI response. Please ensure your backend (port 8000) is running.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', height: '70vh' }}>
      <div style={{ flex: 1, overflowY: 'auto', paddingBottom: '1rem' }}>
        {messages.map((msg, idx) => (
          <div
            key={idx}
            style={{
              marginBottom: '0.75rem',
              textAlign: msg.sender === 'user' ? 'right' : 'left',
            }}
          >
            <span
              style={{
                display: 'inline-block',
                padding: '0.5rem 1rem',
                borderRadius: '1rem',
                background: msg.sender === 'user' ? 'var(--accent-primary)' : 'var(--bg-card)',
                color: msg.sender === 'user' ? 'var(--text-inverse)' : 'var(--text-primary)',
                maxWidth: '70%',
              }}
            >
              {msg.text}
            </span>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <div style={{ display: 'flex', gap: '0.5rem' }}>
        <input
          className="form-input"
          placeholder="Type your message..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
        />
        <button className="btn btn-primary" onClick={sendMessage} disabled={loading}>
          {loading ? '...' : 'Send'}
        </button>
      </div>

      <button className="btn btn-secondary mt-2" onClick={onSessionRefresh}>
        Start New Session
      </button>
    </div>
  )
}

export default ChatInterface
