import React, { useState } from 'react';

const FloatingChatWidget = () => {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState([
    { text: "Hello! Ask me anything from the book.", type: "bot" }
  ]);
  const [input, setInput] = useState('');

  const bookId = "46d7623f-a38d-4150-a3f4-bd424692d0af";
  const backendUrl = "https://physical-ai-humanoid-robotics-textbook-production-1b9e.up.railway.app/query";  // بعد میں deployed URL سے بدل دینا

  const sendMessage = async () => {
    if (!input.trim()) return;

    const newMessages = [...messages, { text: input, type: "user" }];
    setMessages(newMessages);
    setInput('');

    try {
      const res = await fetch(backendUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: input, book_id: bookId })
      });

      const data = await res.json();
      setMessages([...newMessages, { text: data.answer || "No answer", type: "bot" }]);
    } catch (err) {
      setMessages([...newMessages, { text: "Error: Cannot connect to server.", type: "bot" }]);
    }
  };

  return (
    <>
      {/* Floating Button */}
      <button
        onClick={() => setOpen(!open)}
        style={{
          position: 'fixed',
          bottom: '30px',
          right: '30px',
          zIndex: 1000,
          background: '#007bff',
          color: 'white',
          border: 'none',
          borderRadius: '50%',
          width: '60px',
          height: '60px',
          fontSize: '28px',
          boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
          cursor: 'pointer'
        }}
      >
        💬
      </button>

      {/* Chat Window */}
      {open && (
        <div style={{
          position: 'fixed',
          bottom: '100px',
          right: '30px',
          width: '380px',
          height: '500px',
          background: 'white',
          borderRadius: '12px',
          boxShadow: '0 8px 30px rgba(0,0,0,0.3)',
          zIndex: 1001,
          display: 'flex',
          flexDirection: 'column'
        }}>
          <div style={{ background: '#007bff', color: 'white', padding: '15px', textAlign: 'center', borderRadius: '12px 12px 0 0' }}>
            Physical AI Chatbot
          </div>
          <div style={{ flex: 1, overflowY: 'auto', padding: '15px', background: '#f9f9f9' }}>
            {messages.map((msg, i) => (
              <div key={i} style={{
                background: msg.type === 'user' ? '#007bff' : '#e9ecef',
                color: msg.type === 'user' ? 'white' : 'black',
                padding: '10px 15px',
                borderRadius: '18px',
                margin: '8px 0',
                maxWidth: '80%',
                alignSelf: msg.type === 'user' ? 'flex-end' : 'flex-start',
                marginLeft: msg.type === 'user' ? 'auto' : '0'
              }}>
                {msg.text}
              </div>
            ))}
          </div>
          <div style={{ display: 'flex', padding: '10px', background: '#f8f9fa' }}>
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Ask a question..."
              style={{ flex: 1, padding: '12px', border: '1px solid #ddd', borderRadius: '25px', outline: 'none' }}
            />
            <button
              onClick={sendMessage}
              style={{ marginLeft: '10px', padding: '12px 20px', background: '#007bff', color: 'white', border: 'none', borderRadius: '25px' }}
            >
              Send
            </button>
          </div>
        </div>
      )}
    </>
  );
};

export default FloatingChatWidget;
