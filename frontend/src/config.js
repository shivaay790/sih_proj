/**
 * Centralized API configuration for InternSathi frontend.
 * All API URLs are derived from environment variables with sensible defaults.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const BOT_API_BASE_URL = import.meta.env.VITE_BOT_API_BASE_URL || 'http://localhost:8001';

export { API_BASE_URL, BOT_API_BASE_URL };
