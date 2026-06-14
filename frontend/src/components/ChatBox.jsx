import { useState } from 'react';
import { sendChatMessage } from '../services/api.js';

const examples = [
  'Is Introduction to Algorithms available in the library?',
  'What is today\'s cafeteria menu?',
  'Is there any AI workshop tomorrow?',
  'What is the attendance rule?',
  'Is there a workshop tomorrow and what is available for lunch?',
];

export default function ChatBox() {
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      text: 'Ask me about library books, cafeteria menu, events, or academic policies.',
      sources: [],
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function submitMessage(textFromChip) {
    const userText = (textFromChip || message).trim();
    if (!userText) return;

    setMessage('');
    setError('');
    setMessages((prev) => [...prev, { role: 'user', text: userText, sources: [] }]);
    setLoading(true);

    try {
      const result = await sendChatMessage(userText);
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: result.answer,
          sources: result.sources || [],
          usedLlm: result.used_llm,
        },
      ]);
    } catch (err) {
      setError(err.message || 'Could not contact backend. Check if FastAPI is running on port 8000.');
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      submitMessage();
    }
  }

  return (
    <section className="chatPanel">
      <div className="chatHeader">
        <div>
          <p className="eyebrow">AI Assistant</p>
          <h2>Campus Query Assistant</h2>
        </div>
        <span className="statusPill">Live MCP Routing</span>
      </div>

      <div className="exampleChips">
        {examples.map((example) => (
          <button key={example} onClick={() => submitMessage(example)}>
            {example}
          </button>
        ))}
      </div>

      <div className="messages">
        {messages.map((item, index) => (
          <div key={`${item.role}-${index}`} className={`message ${item.role}`}>
            <p>{item.text}</p>
            {item.sources?.length > 0 && (
              <div className="sourceTags">
                {item.sources.map((source) => (
                  <span key={source}>{source}</span>
                ))}
                <span>{item.usedLlm ? 'LLM enabled' : 'fallback router'}</span>
              </div>
            )}
          </div>
        ))}
        {loading && <div className="message assistant"><p>Thinking and calling campus servers...</p></div>}
      </div>

      {error && <p className="errorText">{error}</p>}

      <div className="inputRow">
        <textarea
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask something like: What is for lunch today?"
          rows={2}
        />
        <button onClick={() => submitMessage()} disabled={loading}>
          Send
        </button>
      </div>
    </section>
  );
}
