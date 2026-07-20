/**
 * Friends API service
 * Maps to backend /api/v1/friends/*
 */
import apiClient from './client'
import type { Friend, FriendRequest, UserPublic } from '@/types'

// ── Helpers to map Backend UserPreview to Frontend UserPublic ────────────────

function mapUserPreview(preview: any): UserPublic {
  return {
    id: preview.id,
    username: preview.username,
    first_name: preview.first_name,
    last_name: preview.last_name,
    display_name: preview.first_name && preview.last_name 
      ? `${preview.first_name} ${preview.last_name}`.trim() 
      : preview.username,
    avatar_url: preview.avatar_url,
    is_active: true,
    is_online: preview.is_online,
    last_seen: preview.last_seen,
  }
}

export const friendsApi = {
  /**
   * GET /friends/list
   */
  getFriends: async (limit = 50): Promise<Friend[]> => {
    const { data } = await apiClient.get('/friends/list', {
      params: { limit, offset: 0 },
    })
    return data.items.map((item: any) => ({
      id: item.friend.id,
      user: mapUserPreview(item.friend),
      status: 'friend' as const,
      addedAt: item.created_at,
    }))
  },

  /**
   * POST /friends/request/send
   */
  sendFriendRequest: async (userId: string): Promise<FriendRequest> => {
    const { data } = await apiClient.post('/friends/request/send', {
      receiver_id: userId,
    })
    // Construct dummy request object to satisfy return type
    return {
      id: data.request_id,
      from: {} as UserPublic,
      to: { id: userId } as UserPublic,
      status: 'pending',
      createdAt: new Date().toISOString(),
    }
  },

  /**
   * POST /friends/request/accept
   */
  acceptFriendRequest: async (requestId: string): Promise<Friend> => {
    await apiClient.post('/friends/request/accept', {
      request_id: requestId,
      accept: true,
    })
    return {
      id: '',
      user: {} as UserPublic,
      status: 'friend',
      addedAt: new Date().toISOString(),
    }
  },

  /**
   * POST /friends/request/reject
   */
  rejectFriendRequest: async (requestId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/friends/request/reject', {
      request_id: requestId,
      accept: false,
    })
    return { message: data.message || 'Friend request rejected' }
  },

  /**
   * GET /friends/requests/pending
   */
  getFriendRequests: async (status: 'pending' | 'all' = 'pending'): Promise<FriendRequest[]> => {
    const { data } = await apiClient.get('/friends/requests/pending', {
      params: { limit: 50, offset: 0 },
    })
    return data.items.map((item: any) => ({
      id: item.id,
      from: mapUserPreview(item.sender),
      to: { id: item.receiver_id } as UserPublic,
      status: 'pending',
      createdAt: item.created_at,
    }))
  },

  /**
   * POST /friends/remove/{friendId}
   */
  removeFriend: async (friendId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post(`/friends/remove/${friendId}`)
    return { message: data.message || 'Friend removed' }
  },

  /**
   * POST /friends/block
   */
  blockFriend: async (friendId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/friends/block', {
      user_id: friendId,
    })
    return { message: data.message || 'Friend blocked' }
  },

  /**
   * POST /friends/unblock
   */
  unblockFriend: async (friendId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/friends/unblock', {
      user_id: friendId,
    })
    return { message: data.message || 'Friend unblocked' }
  },

  /**
   * POST /friends/request/cancel
   */
  cancelFriendRequest: async (requestId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/friends/request/cancel', {
      request_id: requestId,
    })
    return { message: data.message || 'Friend request cancelled' }
  },

  /**
   * GET /friends/search
   */
  searchUsers: async (query: string, limit = 20, offset = 0): Promise<{ total: number; items: any[] }> => {
    const { data } = await apiClient.get('/friends/search', {
      params: { q: query, limit, offset },
    })
    return data
  },
}
