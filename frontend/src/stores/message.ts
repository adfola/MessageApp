import { defineStore } from 'pinia'
import { ref } from 'vue'
import { messagesApi } from '@/services/api/messages'
import type { Message } from '@/types'
import { useAuthStore } from './auth.store'

export const useMessageStore = defineStore('message', () => {
  const messages = ref<Record<string, Message[]>>({})
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const getMessagesForChat = (chatId: string) => {
    return messages.value[chatId] || []
  }

  const getCacheKey = (chatId: string) => {
    const authStore = useAuthStore()
    return `chat_messages:${authStore.user?.id}:${chatId}`
  }

  const saveToCache = (chatId: string) => {
    try {
      const list = messages.value[chatId] || []
      // Cache the last 50 sent/received messages
      const toCache = list.filter((m) => !m.isPending && !m.isFailed).slice(-50)
      localStorage.setItem(getCacheKey(chatId), JSON.stringify(toCache))
    } catch (err) {
      console.error('Failed to cache messages locally:', err)
    }
  }

  const loadFromCache = (chatId: string) => {
    try {
      const cached = localStorage.getItem(getCacheKey(chatId))
      if (cached) {
        messages.value[chatId] = JSON.parse(cached)
      }
    } catch (err) {
      console.error('Failed to load cached messages:', err)
    }
  }

  const loadMessages = async (chatId: string, limit?: number, offset?: number) => {
    isLoading.value = true
    error.value = null

    // Optimistically load from localStorage first
    if (!messages.value[chatId] || messages.value[chatId].length === 0) {
      loadFromCache(chatId)
    }

    try {
      const data = await messagesApi.getMessages(chatId, limit, offset)

      if (!messages.value[chatId]) {
        messages.value[chatId] = []
      }

      // Merge new messages with cached ones without duplicating
      const existingIds = new Set(messages.value[chatId].map((m) => m.id))
      const newUnique = data.filter((m) => !existingIds.has(m.id))

      messages.value[chatId] = [...newUnique, ...messages.value[chatId]]
      saveToCache(chatId)
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to load messages'
    } finally {
      isLoading.value = false
    }
  }

  const sendMessage = async (chatId: string, content: string, attachments?: File[]) => {
    const authStore = useAuthStore()
    if (!authStore.user) throw new Error('Not authenticated')

    // Create a temporary message for optimistic rendering
    const tempId = `temp-${Date.now()}`
    const tempMsg: Message = {
      id: tempId,
      senderId: authStore.user.id,
      chatId: chatId,
      content: content,
      isEncrypted: false,
      type: 'text',
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      isDeleted: false,
      isPending: true,
      reactions: [],
      isRead: false,
    }

    if (!messages.value[chatId]) {
      messages.value[chatId] = []
    }
    messages.value[chatId].push(tempMsg)

    try {
      const response = await messagesApi.sendMessage(chatId, content, attachments)

      // Replace the temp message with the actual response
      const idx = messages.value[chatId].findIndex((m) => m.id === tempId)
      if (idx >= 0) {
        messages.value[chatId][idx] = response
      } else {
        messages.value[chatId].push(response)
      }

      saveToCache(chatId)
      return response
    } catch (err) {
      const idx = messages.value[chatId].findIndex((m) => m.id === tempId)
      if (idx >= 0) {
        messages.value[chatId][idx].isPending = false
        messages.value[chatId][idx].isFailed = true
      }
      error.value = err instanceof Error ? err.message : 'Failed to send message'
      throw err
    }
  }

  const updateMessage = async (chatId: string, messageId: string, content: string) => {
    try {
      const updatedMessage = await messagesApi.updateMessage(chatId, messageId, content)

      const messages_array = messages.value[chatId] || []
      const index = messages_array.findIndex((m) => m.id === messageId)
      if (index >= 0) {
        messages_array[index] = updatedMessage
      }
      saveToCache(chatId)
      return updatedMessage
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to update message'
      throw err
    }
  }

  const deleteMessage = async (chatId: string, messageId: string) => {
    try {
      await messagesApi.deleteMessage(chatId, messageId)
      const messages_array = messages.value[chatId] || []
      const index = messages_array.findIndex((m) => m.id === messageId)
      if (index >= 0) {
        messages_array.splice(index, 1)
      }
      saveToCache(chatId)
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to delete message'
      throw err
    }
  }

  const addMessage = async (chatId: string, message: Message) => {
    if (!messages.value[chatId]) {
      messages.value[chatId] = []
    }
    
    // Check if it already exists (could be echoed back)
    const exists = messages.value[chatId].some((m) => m.id === message.id)
    if (!exists) {
      messages.value[chatId].push(message)
      saveToCache(chatId)
    }
  }

  const clearMessages = (chatId: string) => {
    delete messages.value[chatId]
  }

  const clearAllMessages = () => {
    messages.value = {}
  }

  const clearError = () => {
    error.value = null
  }

  return {
    messages,
    isLoading,
    error,
    getMessagesForChat,
    loadMessages,
    sendMessage,
    updateMessage,
    deleteMessage,
    addMessage,
    clearMessages,
    clearAllMessages,
    clearError,
  }
})
