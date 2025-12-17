/**
 * Basic chat interface component for the RAG Chatbot
 */

class ChatInterface {
    constructor(containerId, options = {}) {
        this.containerId = containerId;
        this.apiEndpoint = options.apiEndpoint || 'http://localhost:8000';
        this.bookId = options.bookId;
        this.sessionId = options.sessionId || this.generateSessionId();

        this.initializeChat();
    }

    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    initializeChat() {
        const container = document.getElementById(this.containerId);
        if (!container) {
            console.error(`Container with id '${this.containerId}' not found`);
            return;
        }

        // Create chat interface HTML
        container.innerHTML = `
            <div id="chat-container" class="rag-chat-container">
                <div id="chat-header" class="rag-chat-header">
                    <h3>Book Assistant</h3>
                    <div id="chat-status" class="rag-chat-status">Ready</div>
                </div>
                <div id="chat-messages" class="rag-chat-messages">
                    <div class="rag-chat-message system-message">
                        <div class="rag-chat-message-content">
                            Hello! I'm your book assistant. Ask me anything about the book content.
                        </div>
                        <div class="rag-chat-message-timestamp"></div>
                    </div>
                </div>
                <div id="chat-input-container" class="rag-chat-input-container">
                    <textarea
                        id="chat-input"
                        class="rag-chat-input"
                        placeholder="Ask a question about the book..."
                        rows="2"
                    ></textarea>
                    <button id="chat-send-btn" class="rag-chat-send-btn">Send</button>
                </div>
            </div>
        `;

        // Add basic styles if not already present
        this.addBasicStyles();

        // Attach event listeners
        this.attachEventListeners();
    }

    addBasicStyles() {
        // Check if styles are already added
        if (document.getElementById('rag-chat-styles')) {
            return;
        }

        const styles = document.createElement('style');
        styles.id = 'rag-chat-styles';
        styles.textContent = `
            .rag-chat-container {
                display: flex;
                flex-direction: column;
                height: 500px;
                border: 1px solid #ddd;
                border-radius: 8px;
                overflow: hidden;
                font-family: Arial, sans-serif;
            }

            .rag-chat-header {
                background-color: #f5f5f5;
                padding: 12px;
                border-bottom: 1px solid #ddd;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }

            .rag-chat-header h3 {
                margin: 0;
                font-size: 16px;
                color: #333;
            }

            .rag-chat-status {
                font-size: 12px;
                color: #666;
                padding: 4px 8px;
                background-color: #e9ecef;
                border-radius: 12px;
            }

            .rag-chat-messages {
                flex: 1;
                overflow-y: auto;
                padding: 16px;
                background-color: #fafafa;
            }

            .rag-chat-message {
                margin-bottom: 16px;
                display: flex;
                flex-direction: column;
            }

            .rag-chat-message.user-message {
                align-items: flex-end;
            }

            .rag-chat-message.bot-message {
                align-items: flex-start;
            }

            .rag-chat-message.system-message {
                align-items: center;
                text-align: center;
                color: #666;
                font-style: italic;
            }

            .rag-chat-message-content {
                max-width: 80%;
                padding: 10px 14px;
                border-radius: 18px;
                font-size: 14px;
                line-height: 1.4;
            }

            .user-message .rag-chat-message-content {
                background-color: #007bff;
                color: white;
                border-bottom-right-radius: 4px;
            }

            .bot-message .rag-chat-message-content {
                background-color: white;
                border: 1px solid #ddd;
                border-bottom-left-radius: 4px;
            }

            .system-message .rag-chat-message-content {
                background-color: transparent;
                border: none;
                color: #666;
            }

            .rag-chat-message-timestamp {
                font-size: 10px;
                color: #999;
                margin-top: 4px;
                text-align: right;
            }

            .user-message .rag-chat-message-timestamp {
                text-align: right;
            }

            .bot-message .rag-chat-message-timestamp {
                text-align: left;
            }

            .rag-chat-input-container {
                display: flex;
                padding: 12px;
                border-top: 1px solid #ddd;
                background-color: white;
            }

            .rag-chat-input {
                flex: 1;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 18px;
                resize: none;
                font-family: Arial, sans-serif;
                font-size: 14px;
                outline: none;
            }

            .rag-chat-input:focus {
                border-color: #007bff;
            }

            .rag-chat-send-btn {
                margin-left: 8px;
                padding: 10px 16px;
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 18px;
                cursor: pointer;
                font-size: 14px;
            }

            .rag-chat-send-btn:hover {
                background-color: #0056b3;
            }

            .rag-chat-send-btn:disabled {
                background-color: #ccc;
                cursor: not-allowed;
            }

            .rag-typing-indicator {
                display: inline-block;
                padding: 10px 14px;
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 18px;
                font-size: 14px;
                color: #666;
            }
        `;

        document.head.appendChild(styles);
    }

    attachEventListeners() {
        const input = document.getElementById('chat-input');
        const sendBtn = document.getElementById('chat-send-btn');

        sendBtn.addEventListener('click', () => this.handleSendMessage());

        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.handleSendMessage();
            }
        });

        // Add event listener for handling selected text
        document.addEventListener('mouseup', () => {
            this.handleTextSelection();
        });

        // Focus input when chat is initialized
        input.focus();
    }

    handleTextSelection() {
        const selectedText = window.getSelection().toString().trim();

        if (selectedText && selectedText.length > 0) {
            // Check if the selection is within the chat interface
            const chatContainer = document.getElementById(this.containerId);
            const selectionRange = window.getSelection().getRangeAt(0);
            const selectionElement = selectionRange.commonAncestorContainer.parentElement;

            // Only process if the selection is NOT within the chat container
            if (!chatContainer.contains(selectionElement)) {
                // Store the selected text temporarily
                this.currentSelectedText = selectedText;

                // Optional: Show a visual indicator that text has been selected
                this.showSelectionIndicator();
            }
        }
    }

    showSelectionIndicator() {
        // Optional: Show a small button or indicator that selected text is available
        // This could be a floating button near the selected text or in the chat interface
    }

    // Method to ask about the currently selected text
    askAboutSelectedText(question) {
        if (!this.currentSelectedText || this.currentSelectedText.length < 10) {
            alert('Please select some text in the book content first.');
            return;
        }

        // Pre-fill the question in the chat input if provided
        if (question) {
            const input = document.getElementById('chat-input');
            input.value = question;
        }

        // Send the message with the selected text context
        this.handleSendMessage(this.currentSelectedText);
    }

    handleSendMessage(selectedText = null) {
        const input = document.getElementById('chat-input');
        const message = input.value.trim();

        if (!message) {
            return;
        }

        // Add user message to chat
        let displayMessage = message;
        if (selectedText) {
            displayMessage = `About selected text: ${message}`;
        }
        this.addMessage(displayMessage, 'user');

        // Clear input
        input.value = '';

        // Show typing indicator
        const typingId = this.showTypingIndicator();

        // Disable send button while processing
        this.setSendButtonEnabled(false);

        // Call API to get response
        this.getBotResponse(message, selectedText)
            .then(response => {
                // Remove typing indicator
                this.removeTypingIndicator(typingId);

                // Add bot response to chat
                if (response && response.answer) {
                    this.addMessage(response.answer, 'bot', {
                        confidence: response.confidence_score,
                        sources: response.sources
                    });
                } else {
                    this.addMessage("Sorry, I couldn't process your request. Please try again.", 'bot');
                }
            })
            .catch(error => {
                // Remove typing indicator
                this.removeTypingIndicator(typingId);

                // Show error message
                this.addMessage("Sorry, there was an error processing your request. Please try again.", 'bot');
                console.error('Chat API error:', error);
            })
            .finally(() => {
                // Re-enable send button
                this.setSendButtonEnabled(true);
            });
    }

    addMessage(text, sender, metadata = {}) {
        const messagesContainer = document.getElementById('chat-messages');

        const messageDiv = document.createElement('div');
        messageDiv.className = `rag-chat-message ${sender}-message`;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'rag-chat-message-content';
        contentDiv.textContent = text;

        const timestampDiv = document.createElement('div');
        timestampDiv.className = 'rag-chat-message-timestamp';
        timestampDiv.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

        messageDiv.appendChild(contentDiv);
        messageDiv.appendChild(timestampDiv);

        messagesContainer.appendChild(messageDiv);

        // Scroll to bottom
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    showTypingIndicator() {
        const messagesContainer = document.getElementById('chat-messages');
        const typingId = 'typing-' + Date.now();

        const typingDiv = document.createElement('div');
        typingDiv.id = typingId;
        typingDiv.className = 'rag-chat-message bot-message';

        const contentDiv = document.createElement('div');
        contentDiv.className = 'rag-chat-message-content rag-typing-indicator';
        contentDiv.innerHTML = 'Thinking...';

        typingDiv.appendChild(contentDiv);
        messagesContainer.appendChild(typingDiv);

        // Scroll to bottom
        messagesContainer.scrollTop = messagesContainer.scrollHeight;

        return typingId;
    }

    removeTypingIndicator(typingId) {
        const typingElement = document.getElementById(typingId);
        if (typingElement) {
            typingElement.remove();
        }
    }

    setSendButtonEnabled(enabled) {
        const sendBtn = document.getElementById('chat-send-btn');
        sendBtn.disabled = !enabled;
    }

    async getBotResponse(userMessage, selectedText = null) {
        try {
            let endpoint, requestBody;

            if (selectedText) {
                // Use selected text endpoint
                endpoint = `${this.apiEndpoint}/query-selected-text`;
                requestBody = {
                    query: userMessage,
                    selected_text: selectedText,
                    book_id: this.bookId,
                    session_id: this.sessionId
                };
            } else {
                // Use general query endpoint
                endpoint = `${this.apiEndpoint}/query`;
                requestBody = {
                    query: userMessage,
                    book_id: this.bookId,
                    session_id: this.sessionId
                };
            }

            const response = await fetch(endpoint, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestBody)
            });

            if (!response.ok) {
                throw new Error(`API request failed with status ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Error getting bot response:', error);
            throw error;
        }
    }
}

// Export for use in other modules or as a global
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ChatInterface;
} else {
    window.ChatInterface = ChatInterface;

    // Add global function for asking about selected text
    // This allows external code to call window.askAboutSelection(selectedText, question)
    window.askAboutSelection = function(selectedText, question) {
        // Find the first initialized chat interface instance
        if (window._ragChatInstances && window._ragChatInstances.length > 0) {
            const chatInstance = window._ragChatInstances[0];
            if (chatInstance && typeof chatInstance.askAboutSelectedText === 'function') {
                // If selected text is provided, use it directly
                if (selectedText && selectedText.length >= 10) {
                    // Pre-fill the question in the chat input if provided
                    if (question) {
                        const input = document.getElementById('chat-input');
                        if (input) {
                            input.value = question;
                        }
                    }
                    // Call the method to ask about selected text
                    chatInstance.handleSendMessage(selectedText);
                } else {
                    // If no selected text provided, try to get current selection
                    const currentSelection = window.getSelection().toString().trim();
                    if (currentSelection && currentSelection.length >= 10) {
                        if (question) {
                            const input = document.getElementById('chat-input');
                            if (input) {
                                input.value = question;
                            }
                        }
                        chatInstance.handleSendMessage(currentSelection);
                    } else {
                        alert('Please select some text in the book content first or provide text to analyze.');
                    }
                }
                return;
            }
        }

        // If no chat instance is found, alert the user
        alert('Chat interface not initialized yet. Please wait for the chat to load.');
    };
}

// Store instances to allow global access
if (!window._ragChatInstances) {
    window._ragChatInstances = [];
}

// Auto-initialize if data attributes are present
document.addEventListener('DOMContentLoaded', function() {
    const chatContainers = document.querySelectorAll('[data-rag-chat]');
    chatContainers.forEach(container => {
        const bookId = container.getAttribute('data-book-id');
        const apiEndpoint = container.getAttribute('data-api-endpoint') || 'http://localhost:8000';

        if (bookId) {
            const chatInstance = new ChatInterface(container.id, {
                bookId: bookId,
                apiEndpoint: apiEndpoint
            });

            // Store the instance for global access
            window._ragChatInstances.push(chatInstance);
        }
    });
});