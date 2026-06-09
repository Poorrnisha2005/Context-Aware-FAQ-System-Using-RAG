const ChatMessage = ({ sender, text, sourceChunks, apiFailed }) => {
    if (sender === "user") {
        return (
            <div className="msg msg-user">
                <div className="msg-label">You</div>
                <div className="msg-bubble">{text}</div>
            </div>
        );
    }

    return (
        <div className="msg msg-bot">
            <div className="msg-label">
                <span>🧠</span> DocuMind AI
            </div>
            <div className="msg-bubble">
                <div className="msg-answer">{text}</div>

                {sourceChunks && sourceChunks.length > 0 && !apiFailed && (
                    <details className="msg-sources">
                        <summary>
                            📎 View Source Passages ({sourceChunks.length})
                        </summary>
                        <div className="source-list">
                            {sourceChunks.map((chunk, i) => (
                                <div key={i} className="source-card">
                                    <div className="source-card-label">
                                        📄 Passage {i + 1}
                                    </div>
                                    <p>
                                        {chunk.length > 400
                                            ? chunk.substring(0, 400) + "..."
                                            : chunk}
                                    </p>
                                </div>
                            ))}
                        </div>
                    </details>
                )}
            </div>
        </div>
    );
};

export default ChatMessage;