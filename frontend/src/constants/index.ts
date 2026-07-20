// API configuration
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'
export const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000/ws'

// App config
export const APP_NAME = 'SecureChat'
export const APP_VERSION = '1.0.0'

// Pagination
export const DEFAULT_PAGE_SIZE = 20
export const DEFAULT_LIMIT = 50

// Timeouts
export const REQUEST_TIMEOUT = 30000
export const WS_RECONNECT_TIMEOUT = 5000
export const WS_PING_INTERVAL = 30000

// Storage keys
export const STORAGE_KEYS = {
  AUTH_TOKEN: 'auth_token',
  USER: 'user',
  THEME: 'theme',
  LANGUAGE: 'language',
  CRYPTO_KEY: 'crypto_key',
}

// Message constants
export const MESSAGE_TYPES = {
  TEXT: 'text',
  IMAGE: 'image',
  FILE: 'file',
  SYSTEM: 'system',
}

// Notification types
export const NOTIFICATION_TYPES = {
  MESSAGE: 'message',
  FRIEND_REQUEST: 'friend_request',
  FRIEND_ACCEPTED: 'friend_accepted',
  CALL: 'call',
  SYSTEM: 'system',
}

// Friend statuses
export const FRIEND_STATUS = {
  FRIEND: 'friend',
  PENDING: 'pending',
  BLOCKED: 'blocked',
}

// Chat types
export const CHAT_TYPES = {
  DIRECT: 'direct',
  GROUP: 'group',
}
