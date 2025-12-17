/**
 * WidgetConfig.js
 * Configuration for RAG Chatbot Widget
 * Handles API endpoint, appearance, behavior, and session settings
 */

class WidgetConfig {
    constructor() {
        // Default configuration
        this.defaults = {
            apiEndpoint: 'http://127.0.0.1:8000/',
            timeout: 30000, // 30 seconds
            position: 'bottom-right', // bottom-right, bottom-left, top-right, top-left
            theme: 'light', // light, dark
            minimized: false,
            width: 350,
            height: 500,
            showMinimizeButton: true,
            showCloseButton: true,
            autoOpenOnLoad: false,
            enableTextSelection: true,
            title: 'Book Assistant',
            inputPlaceholder: 'Ask a question about the book...',
            colors: {
                primary: '#007bff',
                secondary: '#6c757d',
                background: '#ffffff',
                text: '#212529',
                userMessageBg: '#007bff',
                userMessageText: '#ffffff',
                botMessageBg: '#e9ecef',
                botMessageText: '#212529'
            },
            enableHistory: true,
            maxHistoryMessages: 50,
            enableTypingIndicator: true,
            maxQueryLength: 1000,
            minQueryLength: 10,
            maxSelectedTextLength: 5000,
            minSelectedTextLength: 10,
            enableSession: true,
            sessionTimeout: 3600000, // 1 hour
            retryAttempts: 3,
            showErrorDetails: false
        };

        // Initialize config
        this.config = { ...this.defaults };
        this.loadConfig();
    }

    // Load configuration from window/global, meta tags, or query params
    loadConfig() {
        // 1. Window global
        if (typeof window !== 'undefined' && window.RAG_CHATBOT_CONFIG) {
            this.mergeConfig(window.RAG_CHATBOT_CONFIG);
        }

        // 2. Meta tags
        if (typeof document !== 'undefined') {
            document.querySelectorAll('meta[data-rag-config]').forEach(meta => {
                const key = meta.getAttribute('data-rag-config');
                const value = meta.getAttribute('content');
                if (key && value !== null) this.setConfigValue(key, value);
            });
        }

        // 3. Query params
        if (typeof window !== 'undefined' && window.location) {
            const params = new URLSearchParams(window.location.search);
            params.forEach((value, key) => {
                if (key.startsWith('rag_')) {
                    const configKey = key.substring(4).replace(/_([a-z])/g, (m, p1) => p1.toUpperCase());
                    this.setConfigValue(configKey, value);
                }
            });
        }
    }

    // Merge config object
    mergeConfig(newConfig) {
        if (!newConfig || typeof newConfig !== 'object') return;
        Object.entries(newConfig).forEach(([key, value]) => {
            if (this.defaults.hasOwnProperty(key)) {
                if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
                    this.config[key] = { ...this.config[key], ...value };
                } else {
                    this.config[key] = value;
                }
            }
        });
    }

    // Set a config value with type handling
    setConfigValue(key, value) {
        const defaultValue = this.defaults[key];
        if (defaultValue === undefined) return;

        let convertedValue;
        if (typeof defaultValue === 'boolean') convertedValue = value === 'true' || value === true;
        else if (typeof defaultValue === 'number') convertedValue = Number(value);
        else if (typeof defaultValue === 'string') convertedValue = String(value);
        else if (typeof defaultValue === 'object') {
            try { convertedValue = typeof value === 'string' ? JSON.parse(value) : value; }
            catch (e) { convertedValue = value; }
        } else convertedValue = value;

        this.config[key] = convertedValue;
    }

    // Get a config value
    get(key) {
        return this.config[key];
    }

    // Get all configs
    getAll() {
        return { ...this.config };
    }

    // Set a config
    set(key, value) {
        if (this.defaults.hasOwnProperty(key)) this.config[key] = value;
    }

    // Reset to defaults
    reset() {
        this.config = { ...this.defaults };
        this.loadConfig();
    }

    // Validate config
    validate() {
        const errors = [];
        const validPositions = ['bottom-right', 'bottom-left', 'top-right', 'top-left'];
        const validThemes = ['light', 'dark'];

        if (!validPositions.includes(this.config.position)) errors.push(`position must be one of: ${validPositions.join(', ')}`);
        if (!validThemes.includes(this.config.theme)) errors.push(`theme must be one of: ${validThemes.join(', ')}`);
        if (typeof this.config.width !== 'number' || this.config.width < 200 || this.config.width > 800)
            errors.push('width must be between 200 and 800');
        if (typeof this.config.height !== 'number' || this.config.height < 300 || this.config.height > 1000)
            errors.push('height must be between 300 and 1000');
        if (this.config.minQueryLength < 1 || this.config.minQueryLength > this.config.maxQueryLength)
            errors.push('minQueryLength invalid');
        if (this.config.minSelectedTextLength < 1 || this.config.minSelectedTextLength > this.config.maxSelectedTextLength)
            errors.push('minSelectedTextLength invalid');

        return errors;
    }

    // CSS variables for theme
    getCssVariables() {
        const c = this.config.colors;
        return {
            '--rag-primary-color': c.primary,
            '--rag-secondary-color': c.secondary,
            '--rag-background-color': c.background,
            '--rag-text-color': c.text,
            '--rag-user-message-bg': c.userMessageBg,
            '--rag-user-message-text': c.userMessageText,
            '--rag-bot-message-bg': c.botMessageBg,
            '--rag-bot-message-text': c.botMessageText
        };
    }

    // Widget position styles
    getPositionStyles() {
        const base = { position: 'fixed', zIndex: 10000, width: `${this.config.width}px`, height: `${this.config.height}px` };
        switch (this.config.position) {
            case 'bottom-left': return { ...base, bottom: '20px', left: '20px' };
            case 'top-right': return { ...base, top: '20px', right: '20px' };
            case 'top-left': return { ...base, top: '20px', left: '20px' };
            default: return { ...base, bottom: '20px', right: '20px' };
        }
    }

    // Theme class
    getThemeClass() { return this.config.theme; }

    // Feature check
    isFeatureEnabled(feature) { return this.config[feature] === true; }
}

// Singleton instance
const widgetConfig = new WidgetConfig();

// Exports
if (typeof module !== 'undefined' && module.exports) module.exports = widgetConfig;
else if (typeof window !== 'undefined') {
    window.WidgetConfig = widgetConfig;
    window.getWidgetConfig = () => widgetConfig.getAll();
}
export default widgetConfig;
