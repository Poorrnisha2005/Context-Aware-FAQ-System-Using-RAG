import { useState } from "react";

const ChatInput = ({ onSend, disabled }) => {
    const [input, setInput] = useState("");

    const handleSend = () => {
        if (!input.trim() || disabled) return;
        onSend(input.trim());
        setInput("");
    };

    const handleKeyDown = (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSend();
        }
    };

    return (
        <div className="chat-input-area">
            <div className="chat-input-wrapper">
                <input
                    type="text"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask a question about your document..."
                    disabled={disabled}
                />
                <button
                    className="send-btn"
                    onClick={handleSend}
                    disabled={!input.trim() || disabled}
                    title="Send message"
                >
                    ➤
                </button>
            </div>
        </div>
    );
};

export default ChatInput;