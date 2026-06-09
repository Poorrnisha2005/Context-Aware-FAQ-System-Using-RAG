import { useRef, useEffect } from "react";
import ChatMessage from "./ChatMessage";
import ChatInput from "./ChatInput";
import useChat from "../../hooks/useChat";

const ChatBox = () => {
    const { messages, loading, sendMessage } = useChat();
    const messagesEndRef = useRef(null);

    // Auto-scroll to bottom on new messages
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages, loading]);

    const handleExampleClick = (question) => {
        sendMessage(question);
    };

    return (
        <div className="card chat-panel">
            <div className="card-header">
                <div className="card-header-icon chat-icon-bg">💬</div>
                <div>
                    <h2>Ask Questions</h2>
                    <p>Get instant answers from your document</p>
                </div>
            </div>

            <div className="chat-body">
                <div className="messages-area">
                    {messages.length === 0 && !loading ? (
                        <div className="chat-empty-state">
                            <div className="empty-icon">🔍</div>
                            <h3>Ready to Answer</h3>
                            <p>
                                Upload a document first, then ask any question.
                                The AI will find relevant passages and generate
                                a precise answer.
                            </p>
                            <div className="example-questions">
                                <button
                                    className="example-q"
                                    onClick={() =>
                                        handleExampleClick(
                                            "What is this document about?"
                                        )
                                    }
                                >
                                    💡 "What is this document about?"
                                </button>
                                <button
                                    className="example-q"
                                    onClick={() =>
                                        handleExampleClick(
                                            "Summarize the key points"
                                        )
                                    }
                                >
                                    💡 "Summarize the key points"
                                </button>
                                <button
                                    className="example-q"
                                    onClick={() =>
                                        handleExampleClick(
                                            "What methodology was used?"
                                        )
                                    }
                                >
                                    💡 "What methodology was used?"
                                </button>
                            </div>
                        </div>
                    ) : (
                        <>
                            {messages.map((msg, index) => (
                                <ChatMessage key={index} {...msg} />
                            ))}
                        </>
                    )}

                    {loading && (
                        <div className="typing-indicator">
                            <div className="typing-dots">
                                <span></span>
                                <span></span>
                                <span></span>
                            </div>
                            <span className="typing-text">
                                Searching document & generating answer...
                            </span>
                        </div>
                    )}

                    <div ref={messagesEndRef} />
                </div>

                <ChatInput onSend={sendMessage} disabled={loading} />
            </div>
        </div>
    );
};

export default ChatBox;