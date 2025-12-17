/**
 * Embedding utilities for RAG Chatbot widget
 * Provides functions for embedding the chat widget in various contexts
 */

class EmbeddingUtils {
    /**
     * Embeds the chat widget using script tag injection
     * @param {Object} config - Configuration options for the widget
     * @param {string} config.containerId - ID of the container element
     * @param {string} config.bookId - ID of the book to query
     * @param {string} config.apiEndpoint - API endpoint URL
     * @param {string} [config.position] - Widget position (default: 'bottom-right')
     * @param {string} [config.theme] - Widget theme (default: 'light')
     * @param {boolean} [config.minimized] - Whether widget starts minimized (default: false)
     */
    static embedScript(config) {
        // Validate required parameters
        if (!config.containerId || !config.bookId) {
            console.error('Embedding requires containerId and bookId');
            return false;
        }

        // Create container if it doesn't exist
        let container = document.getElementById(config.containerId);
        if (!container) {
            container = document.createElement('div');
            container.id = config.containerId;
            document.body.appendChild(container);
        }

        // Initialize the widget
        try {
            const widget = new window.ChatWidget(config.containerId, {
                bookId: config.bookId,
                apiEndpoint: config.apiEndpoint || 'http://localhost:8000',
                minimized: config.minimized || false,
                position: config.position || 'bottom-right',
                theme: config.theme || 'light'
            });
            return true;
        } catch (error) {
            console.error('Error initializing chat widget:', error);
            return false;
        }
    }

    /**
     * Creates an iframe for embedding the chat widget
     * @param {Object} config - Configuration options
     * @param {string} config.containerId - ID of the container for the iframe
     * @param {string} config.widgetUrl - URL of the standalone widget page
     * @param {string} config.bookId - ID of the book to query
     * @param {string} config.apiEndpoint - API endpoint URL
     * @param {number} [config.width] - Width of the iframe (default: 350)
     * @param {number} [config.height] - Height of the iframe (default: 500)
     * @returns {boolean} - True if iframe was created successfully
     */
    static embedIframe(config) {
        // Validate required parameters
        if (!config.containerId || !config.widgetUrl || !config.bookId) {
            console.error('Iframe embedding requires containerId, widgetUrl, and bookId');
            return false;
        }

        const container = document.getElementById(config.containerId);
        if (!container) {
            console.error(`Container with ID ${config.containerId} not found`);
            return false;
        }

        // Create iframe element
        const iframe = document.createElement('iframe');
        iframe.id = `rag-chat-iframe-${config.containerId}`;
        iframe.style.width = `${config.width || 350}px`;
        iframe.style.height = `${config.height || 500}px`;
        iframe.style.border = 'none';
        iframe.style.borderRadius = '8px';
        iframe.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)';
        iframe.style.overflow = 'hidden';

        // Build URL with query parameters
        const url = new URL(config.widgetUrl);
        url.searchParams.set('bookId', config.bookId);
        if (config.apiEndpoint) {
            url.searchParams.set('apiEndpoint', config.apiEndpoint);
        }

        iframe.src = url.toString();

        // Add iframe to container
        container.appendChild(iframe);

        return true;
    }

    /**
     * Injects the chat widget script dynamically
     * @param {string} scriptUrl - URL of the widget script
     * @param {Function} callback - Callback function after script loads
     */
    static injectScript(scriptUrl, callback) {
        // Check if script is already loaded
        const existingScript = document.querySelector(`script[src="${scriptUrl}"]`);
        if (existingScript) {
            if (callback) callback();
            return;
        }

        const script = document.createElement('script');
        script.src = scriptUrl;
        script.async = true;

        if (callback) {
            script.onload = callback;
            script.onerror = () => {
                console.error(`Failed to load script: ${scriptUrl}`);
                if (callback) callback(new Error(`Failed to load script: ${scriptUrl}`));
            };
        }

        document.head.appendChild(script);
    }

    /**
     * Creates a floating widget button that opens the chat widget
     * @param {Object} config - Configuration options
     * @param {string} config.buttonText - Text for the floating button
     * @param {string} config.bookId - ID of the book to query
     * @param {string} config.apiEndpoint - API endpoint URL
     * @param {string} [config.position] - Button position (default: 'bottom-right')
     * @param {Function} [config.onButtonClick] - Callback when button is clicked
     */
    static createFloatingButton(config) {
        if (!config.bookId) {
            console.error('Floating button requires bookId');
            return null;
        }

        // Create button element
        const button = document.createElement('button');
        button.id = 'rag-chat-floating-btn';
        button.innerHTML = config.buttonText || '💬';
        button.style.position = 'fixed';
        button.style.zIndex = '9999';
        button.style.border = 'none';
        button.style.borderRadius = '50%';
        button.style.width = '60px';
        button.style.height = '60px';
        button.style.display = 'flex';
        button.style.alignItems = 'center';
        button.style.justifyContent = 'center';
        button.style.fontSize = '24px';
        button.style.cursor = 'pointer';
        button.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)';
        button.style.color = 'white';
        button.style.background = '#007bff';
        button.style.bottom = '20px';

        // Set position
        if (config.position === 'bottom-left') {
            button.style.left = '20px';
        } else {
            // Default to bottom-right
            button.style.right = '20px';
        }

        // Add click event
        button.addEventListener('click', () => {
            if (config.onButtonClick) {
                config.onButtonClick();
            } else {
                // Default behavior: create or show the widget
                this.createDefaultWidget(config);
            }
        });

        // Add to document
        document.body.appendChild(button);

        return button;
    }

    /**
     * Creates a default widget instance
     * @param {Object} config - Configuration options
     * @private
     */
    static createDefaultWidget(config) {
        // Check if widget container already exists
        let container = document.getElementById('rag-chat-default-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'rag-chat-default-container';
            document.body.appendChild(container);
        }

        // Initialize widget if it doesn't already exist
        if (!window._ragDefaultWidget) {
            window._ragDefaultWidget = new window.ChatWidget('rag-chat-default-container', {
                bookId: config.bookId,
                apiEndpoint: config.apiEndpoint || 'http://localhost:8000',
                minimized: false,
                position: 'bottom-right',
                theme: 'light'
            });
        } else {
            // If it exists, just open it
            window._ragDefaultWidget.openWidget();
        }
    }

    /**
     * Auto-detects and initializes widgets based on data attributes
     */
    static autoInitialize() {
        // Initialize widgets with data attributes
        const widgetElements = document.querySelectorAll('[data-rag-widget]');
        widgetElements.forEach(element => {
            const bookId = element.getAttribute('data-book-id');
            const apiEndpoint = element.getAttribute('data-api-endpoint') || 'http://localhost:8000';
            const config = {
                minimized: element.getAttribute('data-minimized') === 'true',
                position: element.getAttribute('data-position') || 'bottom-right',
                theme: element.getAttribute('data-theme') || 'light'
            };

            if (bookId) {
                new window.ChatWidget(element.id, {
                    bookId: bookId,
                    apiEndpoint: apiEndpoint,
                    ...config
                });
            }
        });
    }

    /**
     * Gets the current script's URL for relative path calculations
     * @returns {string} - Current script URL or base URL
     */
    static getCurrentScriptPath() {
        if (document.currentScript) {
            return document.currentScript.src;
        }

        // Fallback: get the last loaded script
        const scripts = document.getElementsByTagName('script');
        if (scripts.length > 0) {
            return scripts[scripts.length - 1].src;
        }

        return window.location.href;
    }

    /**
     * Validates configuration parameters
     * @param {Object} config - Configuration to validate
     * @returns {Array} - Array of validation errors
     */
    static validateConfig(config) {
        const errors = [];

        if (!config.bookId) {
            errors.push('bookId is required');
        }

        if (config.apiEndpoint && !this.isValidUrl(config.apiEndpoint)) {
            errors.push('apiEndpoint must be a valid URL');
        }

        if (config.position && !['bottom-right', 'bottom-left', 'top-right', 'top-left'].includes(config.position)) {
            errors.push('position must be one of: bottom-right, bottom-left, top-right, top-left');
        }

        if (config.theme && !['light', 'dark'].includes(config.theme)) {
            errors.push('theme must be either light or dark');
        }

        return errors;
    }

    /**
     * Validates if a string is a valid URL
     * @param {string} string - String to validate
     * @returns {boolean} - True if valid URL
     */
    static isValidUrl(string) {
        try {
            new URL(string);
            return true;
        } catch (_) {
            return false;
        }
    }

    /**
     * Loads widget configuration from JSON file or URL
     * @param {string} source - Path or URL to configuration
     * @param {Function} callback - Callback function with config data
     */
    static loadConfig(source, callback) {
        fetch(source)
            .then(response => response.json())
            .then(config => {
                if (callback) callback(null, config);
            })
            .catch(error => {
                console.error('Error loading configuration:', error);
                if (callback) callback(error, null);
            });
    }
}

// Export for use in other modules or as a global
if (typeof module !== 'undefined' && module.exports) {
    module.exports = EmbeddingUtils;
} else {
    window.EmbeddingUtils = EmbeddingUtils;
}

// Auto-initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Use a slight delay to ensure other scripts are loaded
    setTimeout(() => {
        if (window.EmbeddingUtils) {
            window.EmbeddingUtils.autoInitialize();
        }
    }, 0);
});