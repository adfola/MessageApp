import axios, { AxiosError } from 'axios'
import type { AxiosInstance } from 'axios'

const REQUEST_TIMEOUT = 30000 // 30s — Argon2 hash/verify can take a few seconds

// Create axios instance
export const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1',
  timeout: REQUEST_TIMEOUT,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Add request interceptor for token
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Add response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    // Handle network timeout with a clear message
    if (error.code === 'ECONNABORTED' || error.message?.toLowerCase().includes('timeout')) {
      return Promise.reject(new Error('Request timed out — the server is taking too long. Please try again.'))
    }

    // If unauthorized, clean up session and redirect to login
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      // Only redirect if we are not already on the login or register page
      const currentPath = window.location.pathname
      if (!currentPath.includes('/auth/login') && !currentPath.includes('/auth/register')) {
        window.location.href = '/auth/login'
      }
    }

    // Extract detailed error message from FastAPI if possible
    const detail = (error.response?.data as any)?.detail
    const message = typeof detail === 'string'
      ? detail
      : (Array.isArray(detail) && detail[0]?.msg)
        ? detail[0].msg
        : error.message || 'An unexpected error occurred'

    return Promise.reject(new Error(message))
  }
)

export default apiClient
