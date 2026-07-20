import apiClient from './client'
import type { User, UserPublic, UpdateProfileRequest } from '../../types'

export const usersApi = {
  /**
   * GET /users/search?q={query}&limit={limit}
   * Search users by username or display name
   */
  searchUsers: async (query: string, limit: number = 20): Promise<UserPublic[]> => {
    if (!query || query.trim().length < 2) return []
    const { data } = await apiClient.get<UserPublic[]>('/users/search', {
      params: { q: query, limit }
    })
    return data
  },

  /**
   * GET /users/{userId}
   * Get public profile of any user by ID
   */
  getUserById: async (userId: string): Promise<UserPublic> => {
    const { data } = await apiClient.get<UserPublic>(`/users/${userId}`)
    return data
  },

  /**
   * PATCH /users/me
   * Update authenticated user's profile info
   */
  updateProfile: async (data: UpdateProfileRequest): Promise<User> => {
    const payload: any = {
      bio: data.bio,
      first_name: data.first_name,
      last_name: data.last_name,
      username: data.username,
      phone_number: data.phone_number,
      status_text: data.status_text,
      public_key: data.public_key,
    }
    const { data: updatedUser } = await apiClient.patch<User>('/users/me', payload)
    return updatedUser
  },

  /**
   * POST /users/me/avatar
   * Upload or update profile picture
   */
  uploadAvatar: async (file: File): Promise<User> => {
    const formData = new FormData()
    formData.append('file', file)
    
    const { data: updatedUser } = await apiClient.post<User>('/users/me/avatar', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
    return updatedUser
  },

  /**
   * PUT /users/me/last-seen
   * Periodic ping to keep user active and update last_seen timestamp
   */
  updateLastSeen: async (): Promise<void> => {
    await apiClient.put('/users/me/last-seen')
  },

  blockUser: async (userId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/friends/block', { user_id: userId })
    return { message: data.message || 'User blocked successfully' }
  },

  unblockUser: async (userId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/friends/unblock', { user_id: userId })
    return { message: data.message || 'User unblocked successfully' }
  },

  getBlockedUsers: async (): Promise<UserPublic[]> => {
    return []
  },
}
