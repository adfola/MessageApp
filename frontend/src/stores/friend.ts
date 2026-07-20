import { defineStore } from 'pinia'
import { ref } from 'vue'
import { friendsApi } from '@/services/api/friends'
import type { Friend, FriendRequest } from '@/types'

export const useFriendStore = defineStore('friend', () => {
  const friends = ref<Friend[]>([])
  const friendRequests = ref<FriendRequest[]>([])
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const loadFriends = async (limit?: number) => {
    isLoading.value = true
    error.value = null

    try {
      const data = await friendsApi.getFriends(limit)
      friends.value = data
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to load friends'
    } finally {
      isLoading.value = false
    }
  }

  const loadFriendRequests = async (status: 'pending' | 'all' = 'pending') => {
    isLoading.value = true
    error.value = null

    try {
      const data = await friendsApi.getFriendRequests(status)
      friendRequests.value = data
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to load requests'
    } finally {
      isLoading.value = false
    }
  }

  const sendFriendRequest = async (userId: string) => {
    try {
      const request = await friendsApi.sendFriendRequest(userId)
      return request
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to send request'
      throw err
    }
  }

  const acceptFriendRequest = async (requestId: string) => {
    try {
      const friend = await friendsApi.acceptFriendRequest(requestId)
      friends.value.push(friend)
      friendRequests.value = friendRequests.value.filter((r) => r.id !== requestId)
      return friend
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to accept request'
      throw err
    }
  }

  const rejectFriendRequest = async (requestId: string) => {
    try {
      await friendsApi.rejectFriendRequest(requestId)
      friendRequests.value = friendRequests.value.filter((r) => r.id !== requestId)
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to reject request'
      throw err
    }
  }

  const removeFriend = async (friendId: string) => {
    try {
      await friendsApi.removeFriend(friendId)
      friends.value = friends.value.filter((f) => f.id !== friendId)
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to remove friend'
      throw err
    }
  }

  const cancelFriendRequest = async (requestId: string) => {
    try {
      await friendsApi.cancelFriendRequest(requestId)
      friendRequests.value = friendRequests.value.filter((r) => r.id !== requestId)
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to cancel request'
      throw err
    }
  }

  const clearError = () => {
    error.value = null
  }

  return {
    friends,
    friendRequests,
    isLoading,
    error,
    loadFriends,
    loadFriendRequests,
    sendFriendRequest,
    acceptFriendRequest,
    rejectFriendRequest,
    cancelFriendRequest,
    removeFriend,
    clearError,
  }
})
