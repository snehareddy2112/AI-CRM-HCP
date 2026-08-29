import "../styles/chat.css";
import React, { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import ReactMarkdown from "react-markdown";

import type { RootState } from "../redux/store";
import { addMessage, clearChat } from "../redux/chatSlice";
import { setInteraction } from "../redux/interactionSlice";
import api from "../api/api";

const QUICK_SUGGESTIONS = [
  "📋 Show recent interactions",
  "💡 Suggest follow-up actions",
  "✉️ Draft a follow-up email",
  "📝 Log meeting with Dr. Sarah",
];

export default function ChatPanel() {
  const dispatch = useDispatch();
  const messages = useSelector((state: RootState) => state.chat.messages);
  const activeInteraction = useSelector((state: RootState) => state.interaction);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const sendUserMessage = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || loading) return;

    // Add user message to state
    dispatch(
      addMessage({
        role: "user",
        content: trimmed,
      })
    );

    setInput("");
    setLoading(true);

    try {
      const res = await api.post("/chat/", {
        message: trimmed,
      });

      const data = res.data;
      const reply = data.reply || "Operation completed.";

      // Add AI reply
      dispatch(
        addMessage({
          role: "assistant",
          content: reply,
        })
      );

      // If backend returned an updated/created interaction, update Redux store immediately
      if (data.interaction && typeof data.interaction === "object") {
        dispatch(setInteraction(data.interaction));
      } else {
        // Fallback: check if latest record changed
        try {
          const latest = await api.get("/interactions/latest");
          if (latest.data && latest.data.id !== activeInteraction.id) {
            dispatch(setInteraction(latest.data));
          }
        } catch {
          // Ignore fallback errors
        }
      }
    } catch (err: unknown) {
      console.error("Chat error:", err);
      dispatch(
        addMessage({
          role: "assistant",
          content: "❌ Unable to connect to AI Assistant. Please ensure the backend is running.",
        })
      );
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendUserMessage(input);
    }
  };

  const handleChipClick = (suggestion: string) => {
    let prompt = suggestion;
    if (suggestion.includes("Log meeting with Dr. Sarah")) {
      prompt = "Met Dr. Sarah Jenkins today, discussed Cardivox 20mg, sentiment was very positive, shared trial brochure and scheduled follow-up for next Friday to review prescribing guidelines.";
    } else if (suggestion.includes("Suggest follow-up") && activeInteraction.hcp_name) {
      prompt = `Suggest follow-up actions for ${activeInteraction.hcp_name}`;
    } else if (suggestion.includes("Draft a follow-up email") && activeInteraction.hcp_name) {
      prompt = `Draft a follow-up email for ${activeInteraction.hcp_name}`;
    }
    sendUserMessage(prompt);
  };

  return (
    <div className="crm-card chat-card">
      <div className="chat-header">
        <div className="chat-header-info">
          <div className="assistant-title">🤖 AI Agent Assistant</div>
          <div className="assistant-subtitle">
            LangGraph + Groq LLM • Natural Language HCP Interaction Management
          </div>
        </div>
        {messages.length > 0 && (
          <button
            type="button"
            className="clear-chat-btn"
            onClick={() => dispatch(clearChat())}
            title="Clear Chat History"
          >
            Clear
          </button>
        )}
      </div>

      <div className="chat-messages">
        {messages.length === 0 && (
          <div className="welcome-box">
            <strong>Welcome to the AI-Powered HCP CRM!</strong>
            <p style={{ marginTop: "6px", marginBottom: "10px" }}>
              Type notes in plain English to automatically extract clinical details, view past logs, edit records, or generate follow-up materials.
            </p>
            <div className="example-prompt">
              <em>"Met Dr. Smith at City Hospital. Discussed CardioX 10mg, doctor was very interested. Shared phase 3 study results. Follow up next Tuesday."</em>
            </div>
          </div>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            className={`chat-bubble-row ${message.role === "user" ? "user-row" : "ai-row"}`}
          >
            <div className={`message-bubble ${message.role === "user" ? "user-message" : "ai-message"}`}>
              {message.role === "assistant" ? (
                <div className="markdown-content">
                  <ReactMarkdown>{message.content}</ReactMarkdown>
                </div>
              ) : (
                message.content
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="chat-bubble-row ai-row">
            <div className="message-bubble ai-message thinking-indicator">
              <span className="dot"></span>
              <span className="dot"></span>
              <span className="dot"></span>
              <span className="thinking-text">AI is processing...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Quick Action Suggestion Chips */}
      <div className="quick-chips-bar">
        {QUICK_SUGGESTIONS.map((chip, idx) => (
          <button
            key={idx}
            type="button"
            className="quick-chip"
            onClick={() => handleChipClick(chip)}
            disabled={loading}
          >
            {chip}
          </button>
        ))}
      </div>

      <div className="chat-input-area">
        <textarea
          placeholder="Describe HCP interaction, search past logs, ask for email draft..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={loading}
          rows={2}
        />

        <button
          type="button"
          className="send-btn"
          onClick={() => sendUserMessage(input)}
          disabled={loading || !input.trim()}
        >
          {loading ? "..." : "Send ➔"}
        </button>
      </div>
    </div>
  );
}