// // @ts-check
// // Note: type annotations allow type checking and IDEs autocompletion

// const lightCodeTheme = require('prism-react-renderer').themes.github;
// const darkCodeTheme = require('prism-react-renderer').themes.dracula;

// /** @type {import('@docusaurus/types').Config} */
// const config = {
//   title: 'Robotics Book',
//   tagline: 'A comprehensive guide to robotics and AI',
//   favicon: 'img/favicon.ico',

//   url: 'https://your-docusaurus-site.example.com',
//   baseUrl: '/',

//   organizationName: 'your-org',
//   projectName: 'robotics-book',

//   onBrokenLinks: 'throw',
//   onBrokenMarkdownLinks: 'warn',

//   i18n: {
//     defaultLocale: 'en',
//     locales: ['en'],
//   },

//   presets: [
//     [
//       'classic',
//       ({
//         docs: {
//           sidebarPath: require.resolve('./sidebars.js'),
//           editUrl:
//             'https://github.com/facebook/docusaurus/tree/main/packages/create-docusaurus/templates/shared/',
//         },
//         blog: false,
//         theme: {
//           customCss: require.resolve('./src/css/custom.css'),
//         },
//       }),
//     ],
//   ],

//   themeConfig: ({
//     image: 'img/docusaurus-social-card.jpg',
//     navbar: {
//       title: 'Robotics Book',
//       logo: {
//         alt: 'Robotics Book Logo',
//         src: 'img/logo.svg',
//         width: 40,
//         height: 40,
//       },
//       items: [
//         {
//           type: 'docSidebar',
//           sidebarId: 'tutorialSidebar',
//           position: 'left',
//           label: 'Documentation',
//         },
//         {
//           type: 'dropdown',
//           label: 'Chapters',
//           position: 'left',
//           items: [
//             {
//               label: 'Introduction to AI & Robotics',
//               to: '/docs/introduction-to-ai-robotics',
//             },
//             {
//               label: 'Physical AI Concepts',
//               to: '/docs/physical-ai-concepts',
//             },
//             {
//               label: 'Humanoid Robotics',
//               to: '/docs/humanoid-robotics-overview',
//             },
//           ],
//         },
//         {
//           href: 'https://github.com/sami00712?tab=repositories',
//           label: 'GitHub',
//           position: 'right',
//         },
//       ],
//     },
//     footer: {
//       style: 'dark',
//       links: [
//         {
//           title: 'Documentation',
//           items: [
//             {
//               label: 'Introduction to AI & Robotics',
//               to: '/docs/introduction-to-ai-robotics',
//             },
//             {
//               label: 'Physical AI Concepts',
//               to: '/docs/physical-ai-concepts',
//             },
//             {
//               label: 'Humanoid Robotics',
//               to: '/docs/humanoid-robotics-overview',
//             },
//           ],
//         },
//         {
//           title: 'Quick Links',
//           items: [
//             {
//               label: 'Home',
//               to: '/',
//             },
//             {
//               label: 'Documentation',
//               to: '/docs/introduction-to-ai-robotics',
//             },
//           ],
//         },
//         {
//           title: 'Resources',
//           items: [
//             {
//               label: 'GitHub',
//               href: 'https://github.com/sami00712?tab=repositories',
//             },
//           ],
//         },
//       ],
//       copyright: `Copyright © ${new Date().getFullYear()} Robotics Book. Built with Docusaurus.`,
//     },
//     prism: {
//       theme: lightCodeTheme,
//       darkTheme: darkCodeTheme,
//     },

//     // یہ نیا block ڈال دیا ہے – floating chat تمام پیجز پر آئے گا
//     scripts: [
//       {
//         src: '/static/chat-widget.js',  // یہ فائل ہم بنا لیں گے
//         async: true,
//       },
//     ],
//   }),
// };

// module.exports = config;

// @ts-check
// Note: type annotations allow type checking and IDEs autocompletion

const lightCodeTheme = require('prism-react-renderer').themes.github;
const darkCodeTheme = require('prism-react-renderer').themes.dracula;

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Robotics Book',
  tagline: 'A comprehensive guide to robotics and AI',
  favicon: 'img/favicon.ico',

  // Set the production url of your site here
  url: 'https://your-docusaurus-site.example.com',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployments, it is often '/<projectName>/'
  baseUrl: '/',

  // GitHub pages deployment config.
  organizationName: 'your-org',
  projectName: 'robotics-book',

  onBrokenLinks: 'throw',
  onBrokenMarkdownLinks: 'warn',

  // Even if you don't use internalization, you can use this field to set useful
  // metadata like html lang. For example, if your site is in Chinese, you
  // may want to replace "en" with "zh-Hans".
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: require.resolve('./sidebars.js'),
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          editUrl:
            'https://github.com/facebook/docusaurus/tree/main/packages/create-docusaurus/templates/shared/',
        },
        blog: false,
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      // Replace with your project's social card
      image: 'img/docusaurus-social-card.jpg',
      navbar: {
        title: 'Robotics Book',
        logo: {
          alt: 'Robotics Book Logo',
          src: 'img/logo.svg',
          width: 40,
          height: 40,
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'tutorialSidebar',
            position: 'left',
            label: 'Documentation',
          },
          {
            type: 'dropdown',
            label: 'Chapters',
            position: 'left',
            items: [
              {
                label: 'Introduction to AI & Robotics',
                to: '/docs/introduction-to-ai-robotics',
              },
              {
                label: 'Physical AI Concepts',
                to: '/docs/physical-ai-concepts',
              },
              {
                label: 'Humanoid Robotics',
                to: '/docs/humanoid-robotics-overview',
              },
            ],
          },
          {
            href: 'https://github.com/sami00712?tab=repositories',
            label: 'GitHub',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Documentation',
            items: [
              {
                label: 'Introduction to AI & Robotics',
                to: '/docs/introduction-to-ai-robotics',
              },
              {
                label: 'Physical AI Concepts',
                to: '/docs/physical-ai-concepts',
              },
              {
                label: 'Humanoid Robotics',
                to: '/docs/humanoid-robotics-overview',
              },
            ],
          },
          {
            title: 'Quick Links',
            items: [
              {
                label: 'Home',
                to: '/',
              },
              {
                label: 'Documentation',
                to: '/docs/introduction-to-ai-robotics',
              },
            ],
          },
          {
            title: 'Resources',
            items: [
              {
                label: 'GitHub',
                href: 'https://github.com/sami00712?tab=repositories',
              },
            ],
          },
        ],
        copyright: `Copyright © ${new Date().getFullYear()} Robotics Book. Built with Docusaurus.`,
      },
      prism: {
        theme: lightCodeTheme,
        darkTheme: darkCodeTheme,
      },

      // یہ نیا block ڈال دیا ہے – floating chat تمام پیجز پر آئے گا
      headTags: [
        {
          tagName: 'script',
          attributes: {
            type: 'text/javascript',
          },
          innerHTML: `
            (function() {
              const chatHTML = \`
                <div id="rag-chat-bubble" style="position: fixed; bottom: 20px; right: 20px; z-index: 9999; cursor: pointer;">
                  <button style="background: #007bff; color: white; border: none; border-radius: 50%; width: 60px; height: 60px; font-size: 28px; box-shadow: 0 4px 12px rgba(0,0,0,0.3);">💬</button>
                </div>
                <div id="rag-chat-window" style="display: none; position: fixed; bottom: 90px; right: 20px; width: 380px; height: 520px; background: white; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); z-index: 9999; display: flex; flex-direction: column;">
                  <div style="background: #007bff; color: white; padding: 15px; text-align: center; border-radius: 15px 15px 0 0; font-size: 18px;">Book Chatbot</div>
                  <div id="rag-messages" style="flex: 1; overflow-y: auto; padding: 15px; background: #f8f9fa;">
                    <div style="background: #e9ecef; padding: 12px; border-radius: 18px; margin-bottom: 10px;">Hello! Ask me anything from the book.</div>
                  </div>
                  <div style="display: flex; padding: 10px; background: #fff;">
                    <input id="rag-input" placeholder="Ask a question..." style="flex: 1; padding: 12px; border: 1px solid #ddd; border-radius: 25px; outline: none;">
                    <button onclick="sendRagMessage()" style="margin-left: 10px; padding: 12px 25px; background: #007bff; color: white; border: none; border-radius: 25px;">Send</button>
                  </div>
                </div>
              \`;

              document.body.insertAdjacentHTML('beforeend', chatHTML);

              const bubble = document.getElementById('rag-chat-bubble');
              const window = document.getElementById('rag-chat-window');
              const messages = document.getElementById('rag-messages');
              const input = document.getElementById('rag-input');

              bubble.onclick = () => {
                window.style.display = window.style.display === 'none' ? 'flex' : 'none';
              };

              window.sendRagMessage = async () => {
                const query = input.value.trim();
                if (!query) return;

                messages.innerHTML += \`<div style="background: #007bff; color: white; padding: 12px; border-radius: 18px; margin: 10px 0; max-width: 80%; margin-left: auto;">\${query}</div>\`;
                input.value = '';
                messages.scrollTop = messages.scrollHeight;

                try {
                  const res = await fetch("http://127.0.0.1:8000/query", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({ query: query, book_id: "46d7623f-a38d-4150-a3f4-bd424692d0af" })
                  });

                  const data = await res.json();
                  messages.innerHTML += \`<div style="background: #e9ecef; padding: 12px; border-radius: 18px; margin: 10px 0; max-width: 80%;">\${data.answer || "No answer"}</div>\`;
                } catch (err) {
                  messages.innerHTML += \`<div style="color: red;">Error: Cannot connect to server.</div>\`;
                }
                messages.scrollTop = messages.scrollHeight;
              };

              input.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') sendRagMessage();
              });
            })();
          `,
        },
      ],
    }),
};

module.exports = config;