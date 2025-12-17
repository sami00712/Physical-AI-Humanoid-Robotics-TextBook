import '../components/chat_widget.js'; // Import the main chat widget component

// Basic setup for standalone page
document.addEventListener('DOMContentLoaded', () => {
  const container = document.createElement('div');
  container.id = 'standalone-chatbot';
  document.body.appendChild(container);

  // You can add custom config here later
  console.log('Standalone chatbot widget loaded');
});