import { useState } from "react";
import axios from "axios";

const useChat = () => {
    const [messages, setMessages] = useState([]);
    const [loading, setLoading] = useState(false);

    const sendMessage = async (text) => {
        const updatedMessages = [...messages, { sender: "user", text }];
        setMessages(updatedMessages);
        setLoading(true);

        try {
            const res = await axios.post("http://localhost:8000/ask", {
                question: text,
            });

            setMessages([
                ...updatedMessages,
                {
                    sender: "bot",
                    text: res.data.answer,
                    sourceChunks: res.data.source_chunks || [],
                    apiFailed: res.data.api_failed || false,
                },
            ]);
        } catch (error) {
            console.error(error);
            setMessages([
                ...updatedMessages,
                {
                    sender: "bot",
                    text: "Sorry, something went wrong. Please make sure the backend is running and a document is uploaded.",
                },
            ]);
        }

        setLoading(false);
    };

    return {
        messages,
        loading,
        sendMessage,
    };
};

export default useChat;