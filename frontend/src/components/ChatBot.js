import { useState } from "react";
import axios from "axios";
import { at } from "../api/api";
import "./Chatbot.css";

export default function Chatbot() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = { sender: "user", text: input };
    setMessages((prev) => [...prev, userMessage]);

    try {
      const res = await axios.post(at(8010, "/chat"), {
        query: input,
      });

      const botMessage = { sender: "bot", text: res.data.reply };
      setMessages((prev) => [...prev, botMessage]);
    } catch (err) {
      const errorMsg = { sender: "bot", text: "❌ Error contacting chatbot." };
      setMessages((prev) => [...prev, errorMsg]);
    }

    setInput("");
  };

  return (
    <div className="chatbox-container">
      <h5 className="chatbox-title">🤖 AI Health Chatbot</h5>
      <div className="chatbox-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`chatbox-message ${msg.sender}`}>
            <strong>{msg.sender === "user" ? "You" : "Bot"}:</strong> {msg.text}
          </div>
        ))}
      </div>
      <div className="chatbox-input">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about symptoms, diseases, or drugs..."
        />
        <button onClick={sendMessage}>Send</button>
      </div>
    </div>
  );
}
