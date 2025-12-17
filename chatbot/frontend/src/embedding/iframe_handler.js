/**
 * Iframe embedding handler for RAG Chatbot Widget
 * Manages communication between parent page and iframe widget
 */

class IframeHandler {
    constructor() {
        this.isParent = !window.frameElement; // True if this is the parent page, false if iframe
        this.isIframe = !!window.frameElement; // True if running inside an iframe
        this.iframeId = null;
        this.widgetOrigin = '*'; // Should be configured for production
        this.messageQueue = [];
        this.messageHandlers = new Map();

        if (this.isIframe) {
            this.initIframeMode();
        } else {
            this.initParentMode();
        }
    }

    /**
     * Initialize when running inside an iframe
     */
    initIframeMode() {
        // Listen for messages from parent
        window.addEventListener('message', this.handleMessageFromParent.bind(this), false);

        // Notify parent that iframe is ready
        this.sendMessageToParent({
            type: 'iframe-ready',
            timestamp: Date.now()
        });
    }

    /**
     * Initialize when running as parent page
     */
    initParentMode() {
        // No special initialization needed for parent mode
        // The iframe will be created and managed by other components
    }

    /**
     * Handle messages from parent when running in iframe
     */
    handleMessageFromParent(event) {
        // Verify origin for security (in production, set widgetOrigin to specific domain)
        // if (event.origin !== this.widgetOrigin && this.widgetOrigin !== '*') {
        //     return; // Ignore messages from untrusted origins
        // }

        const message = event.data;

        if (!message || typeof message !== 'object' || !message.type) {
            return;
        }

        // Handle specific message types
        switch (message.type) {
            case 'query':
                this.handleQuery(message);
                break;
            case 'set-book-id':
                this.handleSetBookId(message);
                break;
            case 'set-api-endpoint':
                this.handleSetApiEndpoint(message);
                break;
            case 'get-widget-state':
                this.handleGetWidgetState(message);
                break;
            case 'set-widget-state':
                this.handleSetWidgetState(message);
                break;
            default:
                // Check if there's a custom handler for this message type
                if (this.messageHandlers.has(message.type)) {
                    const handler = this.messageHandlers.get(message.type);
                    handler(message, event);
                }
                break;
        }
    }

    /**
     * Handle query messages from parent
     */
    async handleQuery(message) {
        const { query, selectedText, bookId, callbackId } = message;

        try {
            // Prepare request body based on whether selected text is provided
            let endpoint, requestBody;

            if (selectedText) {
                endpoint = '/query-selected-text';
                requestBody = {
                    query: query,
                    selected_text: selectedText,
                    book_id: bookId || this.getCurrentBookId()
                };
            } else {
                endpoint = '/query';
                requestBody = {
                    query: query,
                    book_id: bookId || this.getCurrentBookId()
                };
            }

            // Get API endpoint (could be passed in message or configured globally)
            const apiEndpoint = message.apiEndpoint || this.getApiEndpoint();
            const url = `${apiEndpoint}${endpoint}`;

            // Make API call
            const response = await fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestBody)
            });

            if (!response.ok) {
                throw new Error(`API request failed: ${response.status} ${response.statusText}`);
            }

            const data = await response.json();

            // Send response back to parent
            this.sendMessageToParent({
                type: 'query-response',
                callbackId: callbackId,
                data: data,
                success: true
            });

        } catch (error) {
            // Send error response back to parent
            this.sendMessageToParent({
                type: 'query-response',
                callbackId: callbackId,
                error: error.message,
                success: false
            });
        }
    }

    /**
     * Handle setting book ID
     */
    handleSetBookId(message) {
        if (message.bookId) {
            // Store book ID in a way that the widget can access it
            if (typeof window !== 'undefined') {
                window.RAG_CHATBOT_CURRENT_BOOK_ID = message.bookId;
            }

            this.sendMessageToParent({
                type: 'book-id-set',
                bookId: message.bookId,
                success: true
            });
        }
    }

    /**
     * Handle setting API endpoint
     */
    handleSetApiEndpoint(message) {
        if (message.apiEndpoint) {
            // Store API endpoint in a way that the widget can access it
            if (typeof window !== 'undefined') {
                window.RAG_CHATBOT_CURRENT_API_ENDPOINT = message.apiEndpoint;
            }

            this.sendMessageToParent({
                type: 'api-endpoint-set',
                apiEndpoint: message.apiEndpoint,
                success: true
            });
        }
    }

    /**
     * Handle getting widget state
     */
    handleGetWidgetState(message) {
        // Get current widget state (this would depend on your widget implementation)
        const state = {
            isOpen: this.getWidgetOpenState(),
            currentBookId: this.getCurrentBookId(),
            apiEndpoint: this.getApiEndpoint(),
            messageHistory: this.getMessageHistory(),
            timestamp: Date.now()
        };

        this.sendMessageToParent({
            type: 'widget-state-response',
            callbackId: message.callbackId,
            state: state,
            success: true
        });
    }

    /**
     * Handle setting widget state
     */
    handleSetWidgetState(message) {
        if (message.state) {
            // Apply the state to the widget
            if (message.state.isOpen !== undefined) {
                this.setWidgetOpenState(message.state.isOpen);
            }

            if (message.state.currentBookId) {
                window.RAG_CHATBOT_CURRENT_BOOK_ID = message.state.currentBookId;
            }

            if (message.state.apiEndpoint) {
                window.RAG_CHATBOT_CURRENT_API_ENDPOINT = message.state.apiEndpoint;
            }

            if (message.state.messageHistory) {
                this.setMessageHistory(message.state.messageHistory);
            }

            this.sendMessageToParent({
                type: 'widget-state-set',
                success: true
            });
        }
    }

    /**
     * Send message to parent window
     */
    sendMessageToParent(message) {
        if (window.parent && window.parent !== window) {
            window.parent.postMessage(message, this.widgetOrigin);
        }
    }

    /**
     * Send message to iframe
     */
    sendMessageToIframe(iframe, message) {
        if (iframe && iframe.contentWindow) {
            iframe.contentWindow.postMessage(message, this.widgetOrigin);
        }
    }

    /**
     * Create and embed an iframe widget
     */
    createIframeWidget(config) {
        // Validate config
        if (!config.containerId || !config.widgetUrl) {
            throw new Error('containerId and widgetUrl are required to create iframe widget');
        }

        // Get container
        const container = document.getElementById(config.containerId);
        if (!container) {
            throw new Error(`Container with id ${config.containerId} not found`);
        }

        // Create iframe element
        const iframe = document.createElement('iframe');
        iframe.id = config.iframeId || `rag-chat-iframe-${Date.now()}`;
        iframe.className = 'rag-chat-iframe';

        // Set iframe attributes
        iframe.style.width = config.width || '350px';
        iframe.style.height = config.height || '500px';
        iframe.style.border = config.border || 'none';
        iframe.style.borderRadius = config.borderRadius || '8px';
        iframe.style.boxShadow = config.boxShadow || '0 4px 12px rgba(0,0,0,0.15)';
        iframe.style.overflow = 'hidden';
        iframe.style.display = config.display || 'block';

        // Build widget URL with parameters
        const url = new URL(config.widgetUrl);
        if (config.bookId) url.searchParams.set('bookId', config.bookId);
        if (config.apiEndpoint) url.searchParams.set('apiEndpoint', config.apiEndpoint);
        if (config.theme) url.searchParams.set('theme', config.theme);
        if (config.minimized !== undefined) url.searchParams.set('minimized', config.minimized.toString());

        iframe.src = url.toString();

        // Add iframe to container
        container.appendChild(iframe);

        // Store iframe reference
        this.iframeId = iframe.id;

        // Set up message listener for responses from iframe
        const messageListener = (event) => {
            if (event.source === iframe.contentWindow) {
                this.handleIframeResponse(event.data, iframe);
            }
        };
        window.addEventListener('message', messageListener);

        // Store the listener for potential cleanup
        iframe.messageListener = messageListener;

        return iframe;
    }

    /**
     * Handle responses from iframe
     */
    handleIframeResponse(message, iframe) {
        if (!message || !message.type) return;

        switch (message.type) {
            case 'iframe-ready':
                console.log('Iframe widget is ready');
                // Optionally notify that iframe is ready
                if (this.messageHandlers.has('iframe-ready')) {
                    this.messageHandlers.get('iframe-ready')(message, iframe);
                }
                break;
            case 'query-response':
                // Handle query response
                if (this.messageHandlers.has('query-response')) {
                    this.messageHandlers.get('query-response')(message, iframe);
                }
                break;
            default:
                // Check for custom handlers
                if (this.messageHandlers.has(message.type)) {
                    this.messageHandlers.get(message.type)(message, iframe);
                }
                break;
        }
    }

    /**
     * Add a message handler for specific message types
     */
    addMessageHandler(type, handler) {
        this.messageHandlers.set(type, handler);
    }

    /**
     * Remove a message handler
     */
    removeMessageHandler(type) {
        this.messageHandlers.delete(type);
    }

    /**
     * Send a query to the iframe widget
     */
    sendQueryToIframe(iframe, query, options = {}) {
        return new Promise((resolve, reject) => {
            const callbackId = `query-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;

            // Store the resolver in a temporary handler
            const responseHandler = (message) => {
                if (message.callbackId === callbackId) {
                    this.removeMessageHandler(`query-response-${callbackId}`);

                    if (message.success) {
                        resolve(message.data);
                    } else {
                        reject(new Error(message.error || 'Query failed'));
                    }
                }
            };

            this.addMessageHandler(`query-response-${callbackId}`, responseHandler);

            // Send query message to iframe
            this.sendMessageToIframe(iframe, {
                type: 'query',
                query: query,
                selectedText: options.selectedText,
                bookId: options.bookId,
                apiEndpoint: options.apiEndpoint,
                callbackId: callbackId
            });

            // Set timeout for response
            setTimeout(() => {
                this.removeMessageHandler(`query-response-${callbackId}`);
                reject(new Error('Query timeout'));
            }, options.timeout || 30000);
        });
    }

    /**
     * Get current book ID
     */
    getCurrentBookId() {
        if (typeof window !== 'undefined' && window.RAG_CHATBOT_CURRENT_BOOK_ID) {
            return window.RAG_CHATBOT_CURRENT_BOOK_ID;
        }
        // Fallback to meta tag or other sources
        const metaBookId = document.querySelector('meta[name="book-id"]');
        return metaBookId ? metaBookId.getAttribute('content') : null;
    }

    /**
     * Get API endpoint
     */
    getApiEndpoint() {
        if (typeof window !== 'undefined' && window.RAG_CHATBOT_CURRENT_API_ENDPOINT) {
            return window.RAG_CHATBOT_CURRENT_API_ENDPOINT;
        }
        // Fallback to meta tag or other sources
        const metaApiEndpoint = document.querySelector('meta[name="api-endpoint"]');
        return metaApiEndpoint ? metaApiEndpoint.getAttribute('content') : 'http://localhost:8000';
    }

    /**
     * Get widget open state (implementation depends on your widget)
     */
    getWidgetOpenState() {
        // This would depend on your specific widget implementation
        return true; // Placeholder
    }

    /**
     * Set widget open state (implementation depends on your widget)
     */
    setWidgetOpenState(open) {
        // This would depend on your specific widget implementation
    }

    /**
     * Get message history (implementation depends on your widget)
     */
    getMessageHistory() {
        // This would depend on your specific widget implementation
        return [];
    }

    /**
     * Set message history (implementation depends on your widget)
     */
    setMessageHistory(history) {
        // This would depend on your specific widget implementation
    }

    /**
     * Destroy the iframe handler and clean up
     */
    destroy() {
        // Remove all message handlers
        this.messageHandlers.clear();

        // Remove event listeners
        window.removeEventListener('message', this.handleMessageFromParent);
    }
}

// Initialize the iframe handler
const iframeHandler = new IframeHandler();

// Export for use in modules or attach to window
if (typeof module !== 'undefined' && module.exports) {
    module.exports = IframeHandler;
} else if (typeof window !== 'undefined') {
    window.IframeHandler = IframeHandler;
    window.iframeHandler = iframeHandler;
}

// For ES6 modules
export default IframeHandler;