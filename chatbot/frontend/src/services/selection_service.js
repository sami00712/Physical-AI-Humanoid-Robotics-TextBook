/**
 * Selection service for RAG Chatbot
 * Provides the global window.askAboutSelection function for selected text queries
 */

class SelectionService {
    constructor() {
        // Initialize any required state
        this.selectedText = null;
        this.lastSelectionTime = null;

        // Bind methods to preserve 'this' context
        this.handleSelection = this.handleSelection.bind(this);
        this.askAboutSelection = this.askAboutSelection.bind(this);

        // Setup event listeners
        this.initEventListeners();
    }

    /**
     * Initialize event listeners for text selection
     */
    initEventListeners() {
        // Listen for text selection
        document.addEventListener('mouseup', this.handleSelection);
        document.addEventListener('touchend', this.handleSelection);
    }

    /**
     * Handle text selection events
     */
    handleSelection() {
        const selectedText = window.getSelection().toString().trim();

        if (selectedText && selectedText.length > 0) {
            this.selectedText = selectedText;
            this.lastSelectionTime = Date.now();
        }
    }

    /**
     * Global function to ask about selected text
     * This will be attached to the window object
     * @param {string} selectedText - The text that was selected (optional)
     * @param {string} question - The question to ask about the selected text
     */
    askAboutSelection(selectedText, question) {
        // If selectedText is provided as parameter, use it directly
        const textToUse = selectedText || this.selectedText;

        // Validate inputs
        if (!textToUse || textToUse.length < 10) {
            // If no text provided, try to get current selection
            if (!selectedText) {
                const currentSelection = window.getSelection().toString().trim();
                if (currentSelection && currentSelection.length >= 10) {
                    return this._processSelectionQuery(currentSelection, question);
                }
            }

            console.warn('No text selected or provided. Please select text in the document or provide text as parameter.');
            return Promise.reject(new Error('No valid text provided'));
        }

        return this._processSelectionQuery(textToUse, question);
    }

    /**
     * Process the selection query with the RAG API
     * @param {string} selectedText - The text that was selected
     * @param {string} question - The question to ask
     * @private
     */
    _processSelectionQuery(selectedText, question) {
        return new Promise((resolve, reject) => {
            // Find the book ID from the page or configuration
            const bookId = this._getBookId();
            if (!bookId) {
                console.error('Book ID not found. Please ensure data-book-id is set on the body or a parent element.');
                reject(new Error('Book ID not found'));
                return;
            }

            // Use the API endpoint from configuration or default
            const apiEndpoint = this._getApiEndpoint();
            const url = `${apiEndpoint}/query-selected-text`;

            // Prepare the query
            const query = question || 'Can you explain this text?';

            // Create request body
            const requestBody = {
                query: query,
                selected_text: selectedText,
                book_id: bookId
            };

            // Make the API call
            fetch(url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestBody)
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`API request failed with status ${response.status}: ${response.statusText}`);
                }
                return response.json();
            })
            .then(data => {
                console.log('Selected text query response:', data);
                resolve(data);

                // Optionally display the response in the chat widget
                this._displayResponseInWidget(data, query);
            })
            .catch(error => {
                console.error('Error in selected text query:', error);
                reject(error);
            });
        });
    }

    /**
     * Display the response in the chat widget if available
     * @param {Object} response - The API response
     * @param {string} query - The original query
     * @private
     */
    _displayResponseInWidget(response, query) {
        // Try to find and interact with the chat widget
        if (window.ChatInterface) {
            // Look for an existing chat instance
            if (window._ragChatInstances && window._ragChatInstances.length > 0) {
                const chatInstance = window._ragChatInstances[0];
                if (chatInstance && typeof chatInstance.addMessage === 'function') {
                    // Add the query and response to the chat
                    chatInstance.addMessage(`About selection: ${query}`, 'user');
                    chatInstance.addMessage(response.answer, 'bot', {
                        confidence: response.confidence_score,
                        sources: response.sources
                    });
                }
            }
        } else if (window.ChatWidget) {
            // Look for an existing widget instance
            if (window._ragChatWidgetInstances && window._ragChatWidgetInstances.length > 0) {
                const widgetInstance = window._ragChatWidgetInstances[0];
                if (widgetInstance && typeof widgetInstance.addMessage === 'function') {
                    // Add the query and response to the widget
                    widgetInstance.addMessage(`About selection: ${query}`, 'user');
                    widgetInstance.addMessage(response.answer, 'bot', {
                        confidence: response.confidence_score,
                        sources: response.sources
                    });
                }
            }
        }
    }

    /**
     * Get the book ID from the page configuration
     * @returns {string|null} - The book ID or null if not found
     * @private
     */
    _getBookId() {
        // Try to get book ID from various sources
        // 1. From body data attribute
        const bodyBookId = document.body.getAttribute('data-book-id');
        if (bodyBookId) return bodyBookId;

        // 2. From a meta tag
        const metaBookId = document.querySelector('meta[name="book-id"]');
        if (metaBookId && metaBookId.content) return metaBookId.content;

        // 3. From a configuration object if available
        if (window.RAG_CHATBOT_CONFIG && window.RAG_CHATBOT_CONFIG.bookId) {
            return window.RAG_CHATBOT_CONFIG.bookId;
        }

        // 4. From the first element with data-book-id
        const firstElementWithBookId = document.querySelector('[data-book-id]');
        if (firstElementWithBookId) {
            return firstElementWithBookId.getAttribute('data-book-id');
        }

        return null;
    }

    /**
     * Get the API endpoint from configuration
     * @returns {string} - The API endpoint URL
     * @private
     */
    _getApiEndpoint() {
        // Try to get API endpoint from various sources
        // 1. From configuration object
        if (window.RAG_CHATBOT_CONFIG && window.RAG_CHATBOT_CONFIG.apiEndpoint) {
            return window.RAG_CHATBOT_CONFIG.apiEndpoint;
        }

        // 2. From a meta tag
        const metaApiEndpoint = document.querySelector('meta[name="api-endpoint"]');
        if (metaApiEndpoint && metaApiEndpoint.content) {
            return metaApiEndpoint.content;
        }

        // 3. Default to localhost
        return 'http://localhost:8000';
    }

    /**
     * Get the currently selected text
     * @returns {string|null} - The selected text or null if none
     */
    getCurrentSelection() {
        return this.selectedText;
    }

    /**
     * Clear the current selection
     */
    clearSelection() {
        this.selectedText = null;
        this.lastSelectionTime = null;
    }
}

// Initialize the selection service
const selectionService = new SelectionService();

// Attach the global function to the window object
// This allows external code to call window.askAboutSelection(selectedText, question)
if (typeof window !== 'undefined') {
    window.askAboutSelection = function(selectedText, question) {
        return selectionService.askAboutSelection(selectedText, question);
    };

    // Also attach the service itself for advanced usage
    window.SelectionService = selectionService;
}

// Export for use in other modules if using module system
if (typeof module !== 'undefined' && module.exports) {
    module.exports = SelectionService;
}

// For ES6 modules
export default SelectionService;