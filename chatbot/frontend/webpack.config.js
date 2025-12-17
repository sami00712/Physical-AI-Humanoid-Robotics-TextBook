/**
 * Webpack configuration for RAG Chatbot Widget
 * Creates a bundled widget with <200KB target size
 */
const path = require('path');
const HtmlWebpackPlugin = require('html-webpack-plugin');
const MiniCssExtractPlugin = require('mini-css-extract-plugin');
const TerserPlugin = require('terser-webpack-plugin');

module.exports = (env, argv) => {
    const isProduction = argv.mode === 'production';
    const isDevelopment = !isProduction;

    return {
        entry: {
            // Main widget bundle
            'chat-widget': './src/components/chat_widget.js',
            // Standalone widget page
            'standalone-widget': './src/standalone/widget.js',
            // Selection service (for external integration)
            'selection-service': './src/services/selection_service.js',
            // Embedding utilities
            'embedding-utils': './src/utils/embedding_utils.js'
        },

        output: {
            path: path.resolve(__dirname, 'dist'),
            filename: isProduction ? '[name].[contenthash].js' : '[name].js',
            clean: true,
            // Set public path for CDN deployment
            publicPath: './',
            // Limit chunk size to keep bundle small
            // chunkSize: 200000 // 200KB
        },

        module: {
            rules: [
                {
                    test: /\.js$/,
                    exclude: /node_modules/,
                    use: {
                        loader: 'babel-loader',
                        options: {
                            presets: [
                                ['@babel/preset-env', {
                                    targets: {
                                        browsers: ['> 1%', 'last 2 versions', 'not dead']
                                    }
                                }]
                            ],
                            plugins: [
                                '@babel/plugin-transform-runtime'
                            ]
                        }
                    }
                },
                {
                    test: /\.css$/,
                    use: [
                        isDevelopment ? 'style-loader' : MiniCssExtractPlugin.loader,
                        'css-loader'
                    ]
                },
                {
                    test: /\.(png|jpe?g|gif|svg|webp)$/i,
                    type: 'asset/resource',
                    generator: {
                        filename: 'images/[name].[hash:8][ext]'
                    }
                },
                {
                    test: /\.(woff|woff2|eot|ttf|otf)$/i,
                    type: 'asset/resource',
                    generator: {
                        filename: 'fonts/[name].[hash:8][ext]'
                    }
                }
            ]
        },

        plugins: [
            new HtmlWebpackPlugin({
                template: './src/standalone/widget-template.html',
                filename: 'widget.html',
                chunks: ['standalone-widget'],
                minify: isProduction && {
                    removeComments: true,
                    collapseWhitespace: true,
                    removeRedundantAttributes: true,
                    useShortDoctype: true,
                    removeEmptyAttributes: true,
                    removeStyleLinkTypeAttributes: true,
                    keepClosingSlash: true,
                    minifyJS: true,
                    minifyCSS: true,
                    minifyURLs: true,
                },
            }),

            new HtmlWebpackPlugin({
                template: './src/embed/embed-template.html',
                filename: 'embed.html',
                chunks: ['chat-widget'],
                minify: isProduction && {
                    removeComments: true,
                    collapseWhitespace: true,
                    removeRedundantAttributes: true,
                    useShortDoctype: true,
                    removeEmptyAttributes: true,
                    removeStyleLinkTypeAttributes: true,
                    keepClosingSlash: true,
                    minifyJS: true,
                    minifyCSS: true,
                    minifyURLs: true,
                },
            }),

            new MiniCssExtractPlugin({
                filename: isProduction ? '[name].[contenthash].css' : '[name].css',
            })
        ],

        optimization: {
            minimize: isProduction,
            minimizer: [
                new TerserPlugin({
                    terserOptions: {
                        compress: {
                            drop_console: true, // Remove console logs in production
                            drop_debugger: true,
                            pure_funcs: ['console.log', 'console.info', 'console.warn'], // Remove specific console calls
                        },
                        mangle: {
                            properties: {
                                regex: /^__/,
                            },
                        },
                        format: {
                            comments: false, // Remove comments
                        },
                    },
                    extractComments: false,
                }),
            ],
            splitChunks: {
                chunks: 'all',
                cacheGroups: {
                    // Vendor code splitting
                    vendor: {
                        test: /[\\/]node_modules[\\/]/,
                        name: 'vendors',
                        chunks: 'all',
                        priority: 10,
                        maxSize: 200000, // 200KB max per chunk
                    },
                    // Common code splitting
                    common: {
                        name: 'common',
                        minChunks: 2,
                        chunks: 'all',
                        priority: 5,
                        enforce: true,
                        maxSize: 150000, // 150KB max per chunk
                    }
                }
            },
            runtimeChunk: {
                name: 'runtime',
            }
        },

        resolve: {
            extensions: ['.js', '.json'],
            alias: {
                '@': path.resolve(__dirname, 'src'),
                '@components': path.resolve(__dirname, 'src/components'),
                '@services': path.resolve(__dirname, 'src/services'),
                '@utils': path.resolve(__dirname, 'src/utils'),
                '@assets': path.resolve(__dirname, 'src/assets'),
            }
        },

        devtool: isDevelopment ? 'eval-source-map' : 'source-map',

        devServer: {
            static: {
                directory: path.join(__dirname, 'dist'),
            },
            compress: true,
            port: 9000,
            open: true,
            hot: true,
            client: {
                overlay: {
                    errors: true,
                    warnings: false,
                },
            },
        },

        performance: {
            maxAssetSize: 200000, // 200KB max
            maxEntrypointSize: 200000, // 200KB max
            hints: isProduction ? 'error' : 'warning'
        }
    };
};