/**
 * Messages API service
 * Wraps chats API to fetch and manage messages.
 */
import chatsApi, { type BackendMessage } from './chats'
import apiClient from './client'
import type { Message } from '@/types'
import { useAuthStore } from '@/stores/auth.store'
import { useChatStore } from '@/stores/chat'

export function mapMessage(msg: BackendMessage): Message {
  return {
    id: msg.id,
    senderId: msg.sender_id,
    chatId: msg.chat_id,
    content: msg.content,
    isEncrypted: false,
    type: msg.attachment_type ? msg.attachment_type : 'text',
    attachmentUrl: msg.attachment_url,
    attachmentType: msg.attachment_type,
    createdAt: msg.created_at,
    updatedAt: msg.updated_at,
    isDeleted: false,
    reactions: [], // reactions can be mapped if populated in schemas
    isRead: msg.is_read,
    readAt: msg.read_at,
    isEdited: msg.is_edited,
    editedAt: msg.edited_at,
  }
}

export const messagesApi = {
  /**
   * GET /chats/messages/{chatId}
   */
  getMessages: async (chatId: string, limit = 50, offset = 0): Promise<Message[]> => {
    const data = await chatsApi.getMessages(chatId, limit, offset)
    // Map backend items to frontend format (newest first / order check)
    return data.items.map(mapMessage)
  },

  /**
   * POST /chats/message/send
   * Resolves recipient_id from chatStore participants and calls send.
   */
  sendMessage: async (chatId: string, content: string, attachments?: File[]): Promise<Message> => {
    const authStore = useAuthStore()
    const chatStore = useChatStore()
    const currentUserId = authStore.user?.id

    const chat = chatStore.chats.find((c) => c.id === chatId)
    if (!chat) throw new Error('Chat not found')

    const recipient = chat.participants.find((p) => p.id !== currentUserId)
    if (!recipient) throw new Error('Recipient not found in chat')

    let attachmentUrl: string | undefined = undefined
    let attachmentType: string | undefined = undefined

    // Upload file attachment first if provided
    if (attachments && attachments.length > 0) {
      const file = attachments[0]
      try {
        const formData = new FormData()
        formData.append('file', file)
        const { data: uploadRes } = await apiClient.post<{ url: string; type: string }>('/chats/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        })
        attachmentUrl = uploadRes.url
        attachmentType = uploadRes.type || (file.type.startsWith('image/') ? 'image' : 'file')
      } catch (err) {
        console.error('Failed to upload attachment:', err)
      }
    }

    const data = await chatsApi.sendMessage(recipient.id, content || '', attachmentUrl, attachmentType)
    return mapMessage(data.message)
  },

  /**
   * PUT /chats/message/edit
   */
  updateMessage: async (chatId: string, messageId: string, content: string): Promise<Message> => {
    const data = await chatsApi.editMessage(messageId, content)
    return mapMessage(data.message)
  },

  /**
   * DELETE /chats/message/delete
   */
  deleteMessage: async (chatId: string, messageId: string): Promise<{ message: string }> => {
    const data = await chatsApi.deleteMessage(messageId)
    return { message: data.message }
  },

  /**
   * POST /chats/message/react
   */
  reactToMessage: async (chatId: string, messageId: string, emoji: string): Promise<{ message: string }> => {
    const data = await chatsApi.reactToMessage(messageId, emoji)
    return { message: data.message }
  },

  /**
   * Remove emoji reaction (dummy fallback for compatibility)
   */
  removeReaction: async (chatId: string, messageId: string, emoji: string): Promise<{ message: string }> => {
    return { message: 'Reaction removed' }
  },
}
