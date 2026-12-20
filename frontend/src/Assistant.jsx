import { useState } from "react";
import { askAssistant } from "./api";

export default function Assistant({ onClose }) {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    const text = question.trim();
    if (text.length < 3) {
      setError("Please type at least 3 characters.");
      return;
    }
    setError("");
    setBusy(true);
    try {
      const data = await askAssistant(text);
      setMessages((prev) => [
        ...prev,
        { question: text, answer: data.answer, sources: data.sources },
      ]);
      setQuestion("");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal modal-wide" onClick={(e) => e.stopPropagation()}>
        <h2>Ask the assistant</h2>
        <p className="muted">Ask about booking and cancellation rules.</p>

        <div className="chat-log">
          {messages.length === 0 && !busy && (
            <p className="muted">Try: "Can I get a refund if I cancel?"</p>
          )}
          {messages.map((m, i) => (
            <div key={i} className="chat-pair">
              <div className="chat-q">{m.question}</div>
              <div className="chat-a">
                {m.answer.replace(/\*\*/g, "")}
                {m.sources && m.sources.length > 0 && (
                  <details className="chat-sources">
                    <summary>Sources</summary>
                    {m.sources.map((s, j) => (
                      <p key={j}>[{j + 1}] {s}</p>
                    ))}
                  </details>
                )}
              </div>
            </div>
          ))}
          {busy && <p className="muted">Thinking... the first answer can take a while.</p>}
        </div>

        {error && <div className="error">{error}</div>}

        <form className="chat-form" onSubmit={handleSubmit}>
          <input
            type="text"
            placeholder="Type your question"
            value={question}
            maxLength={300}
            onChange={(e) => setQuestion(e.target.value)}
          />
          <button className="primary" type="submit" disabled={busy}>
            Ask
          </button>
        </form>

        <button className="link cancel" onClick={onClose}>
          Close
        </button>
      </div>
    </div>
  );
}