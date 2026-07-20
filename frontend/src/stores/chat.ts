import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { chatsApi } from '@/services/api/chats'
import type { Chat } from '@/types'

export const useChatStore = defineStore('chat', () => {
  const chats = ref<Chat[]>([])
  const currentChatId = ref<string | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const typingUsers = ref<Record<string, Record<string, boolean>>>({})

  const currentChat = computed(() => {
    return chats.value.find((chat) => chat.id === currentChatId.value)
  })

  const unreadCount = computed(() => {
    return chats.value.reduce((total, chat) => total + chat.unreadCount, 0)
  })

  const loadChats = async (limit?: number, offset?: number) => {
    isLoading.value = true
    error.value = null

    try {
      const data = await chatsApi.getChats(limit, offset)
      chats.value = data
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to load chats'
    } finally {
      isLoading.value = false
    }
  }

  const selectChat = async (chatId: string) => {
    currentChatId.value = chatId
    try {
      const chat = await chatsApi.getChatById(chatId)
      const index = chats.value.findIndex((c) => c.id === chatId)
      if (index >= 0) {
        chats.value[index] = chat
      }
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to load chat'
    }
  }

  const createDirectChat = async (userId: string) => {
    try {
      const chat = await chatsApi.createDirectChat(userId)
      chats.value.unshift(chat)
      currentChatId.value = chat.id
      return chat
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to create chat'
      throw err
    }
  }

  const createGroupChat = async (data: { name: string; members: string[] }) => {
    try {
      const chat = await chatsApi.createGroupChat(data)
      chats.value.unshift(chat)
      currentChatId.value = chat.id
      return chat
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to create group'
      throw err
    }
  }

  const updateChat = async (chatId: string, data: Partial<Chat>) => {
    try {
      const updatedChat = await chatsApi.updateChat(chatId, data)
      const index = chats.value.findIndex((c) => c.id === chatId)
      if (index >= 0) {
        chats.value[index] = updatedChat
      }
      return updatedChat
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to update chat'
      throw err
    }
  }

  const deleteChat = async (chatId: string) => {
    try {
      await chatsApi.deleteChat(chatId)
      chats.value = chats.value.filter((c) => c.id !== chatId)
      if (currentChatId.value === chatId) {
        currentChatId.value = null
      }
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to delete chat'
      throw err
    }
  }

  const clearError = () => {
    error.value = null
  }

  const setTyping = (chatId: string, userId: string, isTyping: boolean) => {
    if (!typingUsers.value[chatId]) {
      typingUsers.value[chatId] = {}
    }
    typingUsers.value[chatId][userId] = isTyping
  }

  return {
    chats,
    currentChatId,
    currentChat,
    isLoading,
    error,
    unreadCount,
    typingUsers,
    loadChats,
    selectChat,
    createDirectChat,
    createGroupChat,
    updateChat,
    deleteChat,
    clearError,
    setTyping,
  }
})
