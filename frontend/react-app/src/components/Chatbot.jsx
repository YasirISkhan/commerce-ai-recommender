
import { useState, useEffect } from "react";
import {
  Bot,
  X,
  Send,
  MessageCircle,
} from "lucide-react";

import {
  getProducts,
  getChatUsage,
} from "../services/api";

function Chatbot({ onRecommendations, onComparison }) {
  const [isOpen, setIsOpen] = useState(false);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [remainingQueries, setRemainingQueries] = useState(null);

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      answer:
        "Hello! Welcome to CommerceAI. I'm your AI shopping assistant. Tell me what kind of smartphone you're looking for!",
    },
  ]);

  // Retrieve existing daily usage when the chatbot loads.
  useEffect(() => {
    async function loadUsage() {
      try {
        const usage = await getChatUsage();
        setRemainingQueries(usage.remaining_queries);
      } catch (error) {
        console.error("Unable to load query usage:", error);
      }
    }

    loadUsage();
  }, []);

  async function handleSend(event) {
    event.preventDefault();

    const message = input.trim();

    if (!message || loading || remainingQueries === 0) {
      return;
    }

    setMessages((previous) => [
      ...previous,
      { role: "user", answer: message },
    ]);

    setInput("");
    setLoading(true);

    try {
      const response = await getProducts(message);

      // Update the remaining daily allowance.
      setRemainingQueries(response.remaining_queries);

      // Handle product comparison separately.
      const comparisonProducts =
        response.comparison?.products || [];

      if (comparisonProducts.length > 0) {
        onComparison(comparisonProducts, response.answer);
      } else {
        const recommendations = (
          response.recommendations || []
        )
          .map((item) => item.product)
          .filter(Boolean);

        onRecommendations(recommendations, message);

        setMessages((previous) => [
          ...previous,
          {
            role: "assistant",
            answer: response.answer,
          },
        ]);
      }
    } catch (error) {
      if (error.status === 429) {
        setRemainingQueries(0);

        setMessages((previous) => [
          ...previous,
          {
            role: "assistant",
            answer:
              "You've reached your daily limit of 5 AI queries. Please come back tomorrow!",
          },
        ]);
      } else {
        // Refresh usage in case the backend consumed a query
        // before encountering an error.
        try {
          const usage = await getChatUsage();
          setRemainingQueries(usage.remaining_queries);
        } catch (usageError) {
          console.error("Usage refresh failed:", usageError);
        }

        setMessages((previous) => [
          ...previous,
          {
            role: "assistant",
            answer:
              "Sorry, I couldn't connect to the shopping service. Please try again.",
          },
        ]);
      }

      console.error("Chatbot error:", error);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      {!isOpen && (
        <button
          className="chat-launcher"
          onClick={() => setIsOpen(true)}
          aria-label="Open AI shopping assistant"
        >
          <MessageCircle size={25} />
          <span>AI Shopping Assistant</span>
        </button>
      )}

      {isOpen && (
        <div className="chat-window">
          <div className="chat-header">
            <div className="chat-header-info">
              <div className="chat-bot-icon">
                <Bot size={22} />
              </div>

              <div>
                <strong>Commerce AI</strong>
                <span>Shopping Assistant</span>

                <span
                  style={{
                    display: "block",
                    fontSize: "12px",
                    marginTop: "4px",
                    color:
                      remainingQueries === 0
                        ? "#dc2626"
                        : "inherit",
                  }}
                >
                  {remainingQueries === null
                    ? "Checking daily queries..."
                    : `Daily queries: ${remainingQueries}/5 remaining`}
                </span>
              </div>
            </div>

            <button
              className="chat-close"
              onClick={() => setIsOpen(false)}
              aria-label="Close chatbot"
            >
              <X size={21} />
            </button>
          </div>

          <div className="chat-messages">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`chat-message ${message.role}`}
              >
                <div className="message-bubble">
                  {message.answer}
                </div>
              </div>
            ))}

            {loading && (
              <div className="chat-message assistant">
                <div className="message-bubble typing">
                  Finding suitable smartphones...
                </div>
              </div>
            )}

            {remainingQueries === 0 && (
              <div
                style={{
                  padding: "12px",
                  textAlign: "center",
                  fontSize: "13px",
                  color: "#dc2626",
                }}
              >
                Your daily AI query limit has been reached.
                Please return tomorrow.
              </div>
            )}
          </div>

          <form
            className="chat-input-area"
            onSubmit={handleSend}
          >
            <input
              type="text"
              value={input}
              onChange={(event) =>
                setInput(event.target.value)
              }
              placeholder={
                remainingQueries === 0
                  ? "Daily limit reached"
                  : "Ask about smartphones..."
              }
              disabled={
                loading ||
                remainingQueries === 0
              }
            />

            <button
              type="submit"
              disabled={
                !input.trim() ||
                loading ||
                remainingQueries === 0
              }
              aria-label="Send message"
            >
              <Send size={19} />
            </button>
          </form>
        </div>
      )}
    </>
  );
}

export default Chatbot;
