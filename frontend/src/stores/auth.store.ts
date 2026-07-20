import { defineStore } from 'pinia'
import { useRouter } from 'vue-router'
import {
  login,
  register,
  logout as apiLogout,
  refreshToken as apiRefresh,
  getProfile,
  changePassword as apiChangePassword,
} from '../services/api/auth'
import type { LoginRequest, RegisterRequest, AuthState, AuthToken, User, ChangePasswordRequest } from '../types'
import { useAlert } from '@/composables/useAlert'

const { showAlert } = useAlert()

export const useAuthStore = defineStore('auth', {
  state: (): AuthState => ({
    user: null,
    token: localStorage.getItem('access_token')
      ? ({
          accessToken: localStorage.getItem('access_token')!,
          refreshToken: localStorage.getItem('refresh_token') ?? '',
          tokenType: 'bearer',
          expiresIn: 3600,
        } as AuthToken)
      : null,
    isAuthenticated: !!localStorage.getItem('access_token'),
    isLoading: false,
    error: null,
  }),

  actions: {
    // ── Helpers ────────────────────────────────────────────────────────────
    _saveTokens(token: AuthToken) {
      this.token = token
      this.isAuthenticated = true
      localStorage.setItem('access_token', token.accessToken)
      localStorage.setItem('refresh_token', token.refreshToken)
    },

    _clearSession() {
      this.token = null
      this.user = null
      this.isAuthenticated = false
      this.error = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    },

    // ── Actions ────────────────────────────────────────────────────────────
    async loginUser(payload: LoginRequest) {
      this.isLoading = true
      this.error = null
      try {
        const response = await login(payload)
        this._saveTokens(response.tokens)
        this.user = response.user
        await this.ensureE2EKeys()
        showAlert('Welcome back!', `Logged in as ${response.user.username}`, 'success')
      } catch (err: any) {
        const msg = err?.message || 'Login failed'
        // Provide user-friendly messages for common backend errors
        const friendlyMsg =
          msg.toLowerCase().includes('invalid') || msg.toLowerCase().includes('not found')
            ? 'Invalid username or password. Please check your credentials and try again.'
            : msg.toLowerCase().includes('inactive') || msg.toLowerCase().includes('disabled')
            ? 'Your account has been disabled. Please contact support.'
            : msg
        this.error = friendlyMsg
        showAlert('Login failed', friendlyMsg, 'error')
        throw err
      } finally {
        this.isLoading = false
      }
    },

    async registerUser(payload: RegisterRequest) {
      this.isLoading = true
      this.error = null
      try {
        await register(payload)
        // Registration succeeded — show success and redirect to login
        // (user must login manually; tokens are issued after email verification flow)
        showAlert(
          '🎉 Account created!',
          'Registration successful! Please log in with your new account.',
          'success',
        )
        // Return a special flag so the page can redirect
        return { success: true }
      } catch (err: any) {
        const msg = err?.message || 'Registration failed'
        const friendlyMsg =
          msg.toLowerCase().includes('already exists')
            ? 'That username or email is already taken. Please try a different one.'
            : msg.toLowerCase().includes('timeout')
            ? 'The request timed out. Please try again.'
            : msg
        this.error = friendlyMsg
        showAlert('Registration failed', friendlyMsg, 'error')
        throw err
      } finally {
        this.isLoading = false
      }
    },

    async fetchProfile() {
      try {
        const user = await getProfile()
        this.user = user
      } catch (err) {
        this._clearSession()
      }
    },

    async refreshToken() {
      try {
        const token = await apiRefresh()
        this._saveTokens(token)
      } catch {
        // Refresh failed — session is dead
        this._clearSession()
        window.location.href = '/auth/login'
      }
    },

    async logout() {
      try {
        // Tell backend to blacklist the token in Redis
        await apiLogout()
      } catch {
        // Even if the API call fails, clear locally
      } finally {
        this._clearSession()
      }
    },

    async changePassword(payload: ChangePasswordRequest) {
      this.isLoading = true
      this.error = null
      try {
        await apiChangePassword(payload)
      } catch (err: any) {
        this.error = err?.message || 'Failed to change password'
        showAlert('Password update failed', err?.message || 'Please verify the current password and try again.', 'error')
        throw err
      } finally {
        this.isLoading = false
      }
    },

    async ensureE2EKeys() {
      // E2EE is handled transparently on the backend.
      return
    },

    updateUser(user: User) {
      this.user = user
    },

    async initializeAuth() {
      this.isLoading = true
      this.error = null
      try {
        const token = localStorage.getItem('access_token')
        if (!token) {
          this._clearSession()
          return
        }
        this.user = await getProfile()
        this.isAuthenticated = true
        await this.ensureE2EKeys()
      } catch {
        this._clearSession()
      } finally {
        this.isLoading = false
      }
    },
  },
})