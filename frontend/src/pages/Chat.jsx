import { useCallback, useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  Bot,
  Sparkles,
  Send,
  User,
  LoaderCircle,
  FileText,
  AlertCircle,
  RotateCcw,
  Copy,
  Check,
  RefreshCw,
  Plus,
} from "lucide-react";

import { sendChatMessage } from "../services/api";

const SESSION_KEY = "palm_mind_chat_session_id";
const MESSAGES_KEY = "palm_mind_chat_messages";

function getSavedMessages() {
  try {
    const saved = JSON.parse(localStorage.getItem(MESSAGES_KEY) || "[]");
    return Array.isArray(saved) ? saved : [];
  } catch {
    return [];
  }
}

function formatTime(value) {
  if (!value) return "";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return "";

  return date.toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function TypingIndicator() {
  return (
    <div className="typing-indicator">
      <span className="typing-dots">
        <span />
        <span />
        <span />
      </span>
      <span>Thinking...</span>
    </div>
  );
}

function MessageContent({ content }) {
  return (
    <div className="message-markdown">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          a: ({ children, ...props }) => (
            <a {...props} target="_blank" rel="noopener noreferrer">
              {children}
            </a>
          ),
          pre: ({ children }) => (
            <div className="markdown-code-wrapper">
              <pre>{children}</pre>
            </div>
          ),
        }}
      >
        {content || ""}
      </ReactMarkdown>
    </div>
  );
}

export default function Chat() {
  const [sessionId, setSessionId] = useState(() =>
    localStorage.getItem(SESSION_KEY),
  );

  const [messages, setMessages] = useState(getSavedMessages);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [copiedId, setCopiedId] = useState(null);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  useEffect(() => {
    localStorage.setItem(MESSAGES_KEY, JSON.stringify(messages));
  }, [messages]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
      block: "end",
    });
  }, [messages, loading]);

  const requestAnswer = useCallback(
    async (message, appendUser = true) => {
      const trimmedMessage = message.trim();

      if (!trimmedMessage || loading) return;

      if (appendUser) {
        const userMessage = {
          id: crypto.randomUUID(),
          role: "user",
          content: trimmedMessage,
          createdAt: new Date().toISOString(),
        };

        setMessages((previous) => [...previous, userMessage]);
      }

      setInput("");
      setError("");
      setLoading(true);

      try {
        const response = await sendChatMessage(trimmedMessage, sessionId);

        if (response.session_id) {
          setSessionId(response.session_id);
          localStorage.setItem(SESSION_KEY, response.session_id);
        }

        const assistantMessage = {
          id: crypto.randomUUID(),
          role: "assistant",
          content: response.answer,
          sources: response.sources || [],
          createdAt: new Date().toISOString(),
        };

        setMessages((previous) => [...previous, assistantMessage]);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
            err.message ||
            "Unable to connect to the AI assistant. Please try again.",
        );
      } finally {
        setLoading(false);
      }
    },
    [loading, sessionId],
  );

  const handleSubmit = (event) => {
    event.preventDefault();
    requestAnswer(input);
  };

  const handleNewChat = () => {
    if (loading) return;

    if (
      messages.length > 0 &&
      !window.confirm(
        "Start a new chat? Your current chat will be cleared from this browser.",
      )
    ) {
      return;
    }

    setSessionId(null);
    setMessages([]);
    setInput("");
    setError("");

    localStorage.removeItem(SESSION_KEY);
    localStorage.removeItem(MESSAGES_KEY);

    inputRef.current?.focus();
  };

  const handleCopy = async (message) => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopiedId(message.id);
      window.setTimeout(() => setCopiedId(null), 1800);
    } catch {
      setError("Unable to copy this response. Check your browser permissions.");
    }
  };

  const handleRegenerate = () => {
    if (loading) return;

    const lastUserMessage = [...messages]
      .reverse()
      .find((message) => message.role === "user");

    if (!lastUserMessage) return;

    setMessages((previous) => {
      const lastAssistantIndex = previous.findLastIndex(
        (message) => message.role === "assistant",
      );

      if (lastAssistantIndex === -1) return previous;

      return previous.filter((_, index) => index !== lastAssistantIndex);
    });

    requestAnswer(lastUserMessage.content, false);
  };

  const handleRetry = () => {
    if (loading) return;

    const lastUserMessage = [...messages]
      .reverse()
      .find((message) => message.role === "user");

    if (lastUserMessage) {
      requestAnswer(lastUserMessage.content, false);
    }
  };

  const suggestions = [
    "Summarize my uploaded documents",
    "Find important information",
    "Schedule an interview",
  ];

  const hasUserMessage = messages.some((message) => message.role === "user");

  return (
    <div className="page-content chat-page">
      <div className="welcome-section">
        <div>
          <span className="eyebrow">AI WORKSPACE</span>
          <h1>AI Assistant</h1>
          <p>Ask questions and get answers from your documents.</p>
        </div>

        <button
          type="button"
          className="secondary-button"
          onClick={handleNewChat}
          disabled={loading}
        >
          <Plus size={16} />
          New chat
        </button>
      </div>

      <section className="chat-panel">
        {messages.length === 0 ? (
          <div className="chat-empty">
            <div className="chat-logo">
              <Bot size={30} />
            </div>

            <h2>How can I help you today?</h2>

            <p>
              Ask questions about your uploaded documents or start an interview
              scheduling conversation.
            </p>

            <div className="suggestion-list">
              {suggestions.map((suggestion) => (
                <button
                  type="button"
                  key={suggestion}
                  onClick={() => requestAnswer(suggestion)}
                  disabled={loading}
                >
                  <Sparkles size={16} />
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="chat-messages">
            {messages.map((message, index) => (
              <div
                key={message.id}
                className={`chat-message ${
                  message.role === "user" ? "user-message" : "assistant-message"
                }`}
              >
                <div className="message-avatar">
                  {message.role === "user" ? (
                    <User size={18} />
                  ) : (
                    <Bot size={18} />
                  )}
                </div>

                <div className="message-content">
                  <div className="message-heading">
                    <span className="message-author">
                      {message.role === "user" ? "You" : "Palm Mind AI"}
                    </span>

                    <time className="message-time">
                      {formatTime(message.createdAt)}
                    </time>
                  </div>

                  {message.role === "assistant" ? (
                    <MessageContent content={message.content} />
                  ) : (
                    <p className="message-text">{message.content}</p>
                  )}

                  {message.role === "assistant" && (
                    <div className="message-actions">
                      <button
                        type="button"
                        onClick={() => handleCopy(message)}
                        title="Copy response"
                        aria-label="Copy response"
                      >
                        {copiedId === message.id ? (
                          <Check size={14} />
                        ) : (
                          <Copy size={14} />
                        )}
                        {copiedId === message.id ? "Copied" : "Copy"}
                      </button>

                      {index === messages.length - 1 && (
                        <button
                          type="button"
                          onClick={handleRegenerate}
                          disabled={loading}
                          title="Regenerate response"
                        >
                          <RefreshCw size={14} />
                          Regenerate
                        </button>
                      )}
                    </div>
                  )}

                  {message.sources?.length > 0 && (
                    <div className="message-sources">
                      <strong className="sources-heading">
                        <FileText size={15} />
                        Document sources ({message.sources.length})
                      </strong>

                      {message.sources.map((source, sourceIndex) => (
                        <div
                          className="source-card"
                          key={`${source.document_id || "source"}-${source.chunk_index ?? sourceIndex}`}
                        >
                          <span className="source-filename">
                            {source.filename || "Uploaded document"}
                          </span>

                          <div className="source-metadata">
                            {source.chunk_index !== null &&
                              source.chunk_index !== undefined && (
                                <span className="source-detail">
                                  Chunk {source.chunk_index}
                                </span>
                              )}

                            {typeof source.score === "number" && (
                              <span className="source-detail">
                                Relevance: {(source.score * 100).toFixed(1)}%
                              </span>
                            )}
                          </div>

                          {source.text && (
                            <p className="source-excerpt">{source.text}</p>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="chat-message assistant-message">
                <div className="message-avatar">
                  <Bot size={18} />
                </div>

                <div className="message-content">
                  <span className="message-author">Palm Mind AI</span>
                  <TypingIndicator />
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        )}

        {error && (
          <div className="chat-error">
            <AlertCircle size={17} />
            <span>{error}</span>
            <button
              type="button"
              onClick={handleRetry}
              disabled={loading || !hasUserMessage}
            >
              <RotateCcw size={14} />
              Retry
            </button>
          </div>
        )}

        <form className="chat-input-area" onSubmit={handleSubmit}>
          <textarea
            ref={inputRef}
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                handleSubmit(event);
              }
            }}
            placeholder="Ask anything about your documents..."
            disabled={loading}
            rows={1}
          />

          <button
            type="submit"
            className="chat-send"
            disabled={!input.trim() || loading}
            aria-label="Send message"
          >
            {loading ? (
              <LoaderCircle size={18} className="spinning" />
            ) : (
              <Send size={18} />
            )}
          </button>
        </form>

        <p className="chat-disclaimer">
          <Sparkles size={12} />
          AI-generated responses may contain inaccuracies.
        </p>
      </section>
    </div>
  );
}
