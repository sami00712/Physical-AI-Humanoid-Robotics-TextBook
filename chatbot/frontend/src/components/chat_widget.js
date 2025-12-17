/**
 * Embeddable Chat Widget for RAG Chatbot
 * Designed to be lightweight and easily embeddable in book reading interfaces
 */

class ChatWidget {
    constructor(containerId, options = {}) {
        this.containerId = containerId;
        this.apiEndpoint = options.apiEndpoint || 'http://localhost:8000';
        this.bookId = options.bookId;
        this.sessionId = options.sessionId || this.generateSessionId();
        this.widgetConfig = {
            minimized: options.minimized || false,
            position: options.position || 'bottom-right', // bottom-right, bottom-left, top-right, top-left
            theme: options.theme || 'light', // light, dark
            showMinimizeButton: options.showMinimizeButton !== false, // default to true
            ...options.widgetConfig
        };

        this.isOpen = !this.widgetConfig.minimized;
        this.currentSelectedText = null;

        this.initializeWidget();
    }

    generateSessionId() {
        return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
    }

    initializeWidget() {
        const container = document.getElementById(this.containerId);
        if (!container) {
            console.error(`Container with id '${this.containerId}' not found`);
            return;
        }

        // Create widget HTML structure
        container.innerHTML = `
            <div id="chat-widget-container" class="rag-chat-widget-container ${this.widgetConfig.position} ${this.widgetConfig.theme}">
                <div id="chat-widget-header" class="rag-chat-widget-header">
                    <div class="rag-chat-widget-title">Book Assistant</div>
                    <div class="rag-chat-widget-controls">
                        ${this.widgetConfig.showMinimizeButton ?
                            `<button id="chat-widget-toggle" class="rag-chat-widget-toggle-btn" title="Minimize/Maximize">
                                <span class="toggle-icon">${this.isOpen ? '−' : '+'}</span>
                            </button>` : ''}
                        <button id="chat-widget-close" class="rag-chat-widget-close-btn" title="Close">
                            <span class="close-icon">×</span>
                        </button>
                    </div>
                </div>
                <div id="chat-widget-body" class="rag-chat-widget-body" style="${this.isOpen ? '' : 'display: none;'}">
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
                            placeholder="Ask a question..."
                            rows="2"
                        ></textarea>
                        <button id="chat-send-btn" class="rag-chat-send-btn">Send</button>
                    </div>
                </div>
                <div id="chat-widget-trigger" class="rag-chat-widget-trigger ${this.isOpen ? 'hidden' : ''}" title="Open Chat">
                    💬
                </div>
            </div>
        `;

        // Add widget-specific styles
        this.addWidgetStyles();

        // Attach event listeners
        this.attachWidgetEventListeners();
    }

    addWidgetStyles() {
        // Check if styles are already added
        if (document.getElementById('rag-chat-widget-styles')) {
            return;
        }

        const styles = document.createElement('style');
        styles.id = 'rag-chat-widget-styles';
        styles.textContent = `
            .rag-chat-widget-container {
                position: fixed;
                width: 350px;
                height: 500px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                border-radius: 8px;
                display: flex;
                flex-direction: column;
                z-index: 10000;
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                overflow: hidden;
                transition: all 0.3s ease;
            }

            /* Positioning classes */
            .rag-chat-widget-container.bottom-right {
                bottom: 20px;
                right: 20px;
            }

            .rag-chat-widget-container.bottom-left {
                bottom: 20px;
                left: 20px;
            }

            .rag-chat-widget-container.top-right {
                top: 20px;
                right: 20px;
            }

            .rag-chat-widget-container.top-left {
                top: 20px;
                left: 20px;
            }

            /* Theme classes */
            .rag-chat-widget-container.light {
                background-color: white;
                border: 1px solid #ddd;
            }

            .rag-chat-widget-container.dark {
                background-color: #2c2c2c;
                color: white;
                border: 1px solid #444;
            }

            .rag-chat-widget-header {
                background-color: #f8f9fa;
                padding: 12px 16px;
                border-bottom: 1px solid #ddd;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }

            .dark .rag-chat-widget-header {
                background-color: #3c3c3c;
                border-bottom-color: #444;
                color: white;
            }

            .rag-chat-widget-title {
                font-weight: 600;
                font-size: 14px;
                margin: 0;
            }

            .dark .rag-chat-widget-title {
                color: white;
            }

            .rag-chat-widget-controls {
                display: flex;
                gap: 8px;
            }

            .rag-chat-widget-toggle-btn, .rag-chat-widget-close-btn {
                background: none;
                border: 1px solid transparent;
                width: 28px;
                height: 28px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                cursor: pointer;
                font-size: 16px;
                padding: 0;
            }

            .rag-chat-widget-toggle-btn:hover, .rag-chat-widget-close-btn:hover {
                background-color: #e9ecef;
            }

            .dark .rag-chat-widget-toggle-btn:hover, .dark .rag-chat-widget-close-btn:hover {
                background-color: #4c4c4c;
            }

            .rag-chat-widget-body {
                flex: 1;
                display: flex;
                flex-direction: column;
                overflow: hidden;
            }

            .rag-chat-messages {
                flex: 1;
                overflow-y: auto;
                padding: 16px;
                display: flex;
                flex-direction: column;
            }

            .dark .rag-chat-messages {
                background-color: #1a1a1a;
            }

            .rag-chat-message {
                margin-bottom: 16px;
                display: flex;
                flex-direction: column;
                max-width: 85%;
            }

            .rag-chat-message.user-message {
                align-self: flex-end;
            }

            .rag-chat-message.bot-message {
                align-self: flex-start;
            }

            .rag-chat-message.system-message {
                align-self: center;
                text-align: center;
                color: #666;
                font-style: italic;
                max-width: 90%;
            }

            .dark .rag-chat-message.system-message {
                color: #aaa;
            }

            .rag-chat-message-content {
                padding: 10px 14px;
                border-radius: 18px;
                font-size: 14px;
                line-height: 1.4;
                word-wrap: break-word;
            }

            .user-message .rag-chat-message-content {
                background-color: #007bff;
                color: white;
                border-bottom-right-radius: 4px;
            }

            .bot-message .rag-chat-message-content {
                background-color: #e9ecef;
                border: 1px solid #ddd;
                border-bottom-left-radius: 4px;
            }

            .dark .bot-message .rag-chat-message-content {
                background-color: #3c3c3c;
                border-color: #444;
                color: white;
            }

            .system-message .rag-chat-message-content {
                background-color: transparent;
                border: none;
                color: #666;
                font-size: 12px;
            }

            .dark .system-message .rag-chat-message-content {
                color: #aaa;
            }

            .rag-chat-message-timestamp {
                font-size: 10px;
                color: #999;
                margin-top: 4px;
                text-align: right;
            }

            .dark .rag-chat-message-timestamp {
                color: #777;
            }

            .user-message .rag-chat-message-timestamp {
                text-align: right;
            }

            .bot-message .rag-chat-message-timestamp {
                text-align: left;
            }

            .rag-chat-input-container {
                padding: 12px;
                border-top: 1px solid #ddd;
                background-color: white;
                display: flex;
                gap: 8px;
            }

            .dark .rag-chat-input-container {
                background-color: #2c2c2c;
                border-top-color: #444;
            }

            .rag-chat-input {
                flex: 1;
                padding: 10px 14px;
                border: 1px solid #ddd;
                border-radius: 18px;
                resize: none;
                font-family: inherit;
                font-size: 14px;
                outline: none;
            }

            .dark .rag-chat-input {
                background-color: #3c3c3c;
                border-color: #444;
                color: white;
            }

            .rag-chat-input:focus {
                border-color: #007bff;
            }

            .dark .rag-chat-input:focus {
                border-color: #007bff;
            }

            .rag-chat-send-btn {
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

            .rag-chat-widget-trigger {
                position: fixed;
                width: 60px;
                height: 60px;
                border-radius: 50%;
                background-color: #007bff;
                color: white;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 24px;
                cursor: pointer;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                z-index: 10000;
                bottom: 20px;
                right: 20px;
            }

            .rag-chat-widget-trigger.hidden {
                display: none;
            }

            .rag-typing-indicator {
                display: inline-block;
                padding: 10px 14px;
                background-color: #e9ecef;
                border: 1px solid #ddd;
                border-radius: 18px;
                font-size: 14px;
                color: #666;
            }

            .dark .rag-typing-indicator {
                background-color: #3c3c3c;
                border-color: #444;
                color: #aaa;
            }
        `;

        document.head.appendChild(styles);
    }

    attachWidgetEventListeners() {
        const sendBtn = document.getElementById('chat-send-btn');
        const input = document.getElementById('chat-input');
        const toggleBtn = document.getElementById('chat-widget-toggle');
        const closeBtn = document.getElementById('chat-widget-close');
        const triggerBtn = document.getElementById('chat-widget-trigger');

        // Send button event
        sendBtn.addEventListener('click', () => this.handleSendMessage());

        // Input key events
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.handleSendMessage();
            }
        });

        // Toggle button event
        if (toggleBtn) {
            toggleBtn.addEventListener('click', () => this.toggleWidget());
        }

        // Close button event
        if (closeBtn) {
            closeBtn.addEventListener('click', () => this.closeWidget());
        }

        // Trigger button event (for minimized state)
        if (triggerBtn) {
            triggerBtn.addEventListener('click', () => this.openWidget());
        }

        // Text selection event
        document.addEventListener('mouseup', () => {
            this.handleTextSelection();
        });

        // Focus input when widget is opened
        if (this.isOpen) {
            input.focus();
        }
    }

    toggleWidget() {
        this.isOpen = !this.isOpen;
        const body = document.getElementById('chat-widget-body');
        const toggleBtn = document.getElementById('chat-widget-toggle');
        const triggerBtn = document.getElementById('chat-widget-trigger');

        if (this.isOpen) {
            body.style.display = 'flex';
            triggerBtn.classList.add('hidden');
            if (toggleBtn) {
                toggleBtn.querySelector('.toggle-icon').textContent = '−';
            }
            // Focus input when opened
            const input = document.getElementById('chat-input');
            input.focus();
        } else {
            body.style.display = 'none';
            triggerBtn.classList.remove('hidden');
            if (toggleBtn) {
                toggleBtn.querySelector('.toggle-icon').textContent = '+';
            }
        }
    }

    openWidget() {
        this.isOpen = true;
        const body = document.getElementById('chat-widget-body');
        const triggerBtn = document.getElementById('chat-widget-trigger');

        body.style.display = 'flex';
        triggerBtn.classList.add('hidden');

        // Update toggle button icon
        const toggleBtn = document.getElementById('chat-widget-toggle');
        if (toggleBtn) {
            toggleBtn.querySelector('.toggle-icon').textContent = '−';
        }

        // Focus input
        const input = document.getElementById('chat-input');
        if (input) {
            input.focus();
        }
    }

    closeWidget() {
        // For now, just minimize the widget instead of fully closing
        // In a real implementation, you might want to provide a true close option
        if (this.isOpen) {
            this.toggleWidget();
        }
    }

    handleTextSelection() {
        const selectedText = window.getSelection().toString().trim();

        if (selectedText && selectedText.length > 0) {
            // Check if the selection is within the widget itself
            const widgetContainer = document.getElementById(this.containerId);
            const selectionRange = window.getSelection().getRangeAt(0);
            const selectionElement = selectionRange.commonAncestorContainer.parentElement;

            // Only process if the selection is NOT within the widget container
            if (!widgetContainer.contains(selectionElement)) {
                // Store the selected text temporarily
                this.currentSelectedText = selectedText;

                // Optional: Show a visual indicator that text has been selected
                // This could be a small notification or highlight effect
            }
        }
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
            displayMessage = `About selection: ${message}`;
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

        // Open the widget if it's minimized
        if (!this.isOpen) {
            this.openWidget();
        }

        // Send the message with the selected text context
        this.handleSendMessage(this.currentSelectedText);
    }
}

// Export for use in other modules or as a global
if (typeof module !== 'undefined' && module.exports) {
    module.exports = ChatWidget;
} else {
    window.ChatWidget = ChatWidget;

    // Add global function for asking about selected text (consistent with the original chat component)
    if (!window.askAboutSelection) {
        window.askAboutSelection = function(selectedText, question) {
            // Find any initialized chat widget instances
            if (window._ragChatWidgetInstances && window._ragChatWidgetInstances.length > 0) {
                const widgetInstance = window._ragChatWidgetInstances[0];
                if (widgetInstance && typeof widgetInstance.askAboutSelectedText === 'function') {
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
                        widgetInstance.handleSendMessage(selectedText);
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
                            widgetInstance.handleSendMessage(currentSelection);
                        } else {
                            alert('Please select some text in the book content first or provide text to analyze.');
                        }
                    }
                    return;
                }
            }

            // If no widget instance is found, alert the user
            alert('Chat widget not initialized yet. Please wait for the widget to load.');
        };
    }
}

// Store widget instances to allow global access
if (!window._ragChatWidgetInstances) {
    window._ragChatWidgetInstances = [];
}

// Auto-initialize if data attributes are present
document.addEventListener('DOMContentLoaded', function() {
    const widgetContainers = document.querySelectorAll('[data-rag-widget]');
    widgetContainers.forEach(container => {
        const bookId = container.getAttribute('data-book-id');
        const apiEndpoint = container.getAttribute('data-api-endpoint') || 'http://localhost:8000';
        const config = {
            minimized: container.getAttribute('data-minimized') === 'true',
            position: container.getAttribute('data-position') || 'bottom-right',
            theme: container.getAttribute('data-theme') || 'light'
        };

        if (bookId) {
            const widgetInstance = new ChatWidget(container.id, {
                bookId: bookId,
                apiEndpoint: apiEndpoint,
                ...config
            });

            // Store the instance for global access
            window._ragChatWidgetInstances.push(widgetInstance);
        }
    });
});