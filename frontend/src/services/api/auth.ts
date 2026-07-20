import apiClient from './client'
import type {
  LoginRequest,
  RegisterRequest,
  AuthToken,
  User,
  ChangePasswordRequest
} from '../../types'

// ── Auth calls ──────────────────────────────────────────────────────────────

/**
 * POST /auth/register
 * Backend expects: { email, username, password }
 * Returns: { user: User, tokens: TokenPair }
 */
export async function register(payload: RegisterRequest): Promise<{ user: User; tokens: AuthToken }> {
  const { data } = await apiClient.post('/auth/register', payload)
  return {
    user: data.user,
    tokens: {
      accessToken: data.tokens.access_token,
      refreshToken: data.tokens.refresh_token,
      tokenType: data.tokens.token_type ?? 'bearer',
      expiresIn: data.tokens.expires_in ?? 3600,
    }
  }
}

/**
 * POST /auth/login
 * Backend expects: { username, password }
 * Returns: { user: User, tokens: TokenPair }
 */
export async function login(payload: LoginRequest): Promise<{ user: User; tokens: AuthToken }> {
  const { data } = await apiClient.post('/auth/login', payload)
  return {
    user: data.user,
    tokens: {
      accessToken: data.tokens.access_token,
      refreshToken: data.tokens.refresh_token,
      tokenType: data.tokens.token_type ?? 'bearer',
      expiresIn: data.tokens.expires_in ?? 3600,
    }
  }
}

/**
 * POST /auth/refresh
 * Sends the stored refresh token and gets a new access token
 */
export async function refreshToken(): Promise<AuthToken> {
  const token = localStorage.getItem('refresh_token')
  if (!token) {
    throw new Error('No refresh token available')
  }
  const { data } = await apiClient.post('/auth/refresh', { refresh_token: token })
  return {
    accessToken: data.access_token,
    refreshToken: data.refresh_token ?? token,
    tokenType: data.token_type ?? 'bearer',
    expiresIn: data.expires_in ?? 3600,
  }
}

/**
 * POST /auth/logout
 * Tells the backend to invalidate/blacklist the tokens
 */
export async function logout(): Promise<void> {
  const token = localStorage.getItem('refresh_token')
  if (token) {
    await apiClient.post('/auth/logout', { refresh_token: token })
  }
}

/**
 * GET /users/me
 * Returns the profile of the currently authenticated user
 */
export async function getProfile(): Promise<User> {
  const { data } = await apiClient.get('/users/me')
  return data
}

/**
 * POST /auth/change-password
 * Changes the user password
 */
export async function changePassword(payload: ChangePasswordRequest): Promise<void> {
  await apiClient.post('/auth/change-password', payload)
}

// ── Exported Group for Legacy Pages ──────────────────────────────────────────

export const authApi = {
  register,
  login,
  refreshToken,
  logout,
  getProfile,
  changePassword,
  forgotPassword: async (email: string): Promise<void> => {
    await apiClient.post('/auth/password-reset/request', { email })
  },
  resetPassword: async (token: string, password: string): Promise<void> => {
    await apiClient.post('/auth/password-reset/confirm', {
      token,
      new_password: password,
      confirm_password: password,
    })
  },
  verifyEmail: async (token: string): Promise<void> => {
    await apiClient.post('/auth/email/verify', { token })
  },
  resendVerificationEmail: async (email: string): Promise<void> => {
    await apiClient.post('/auth/email/resend-verification', { email })
  }
}