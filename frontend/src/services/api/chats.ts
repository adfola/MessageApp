/**
 * Chats API service
 * Maps directly to backend /api/v1/chats/*
 */
import apiClient from './client'
import type { Chat, Message, UserPublic } from '@/types'
function mapMessage(msg: BackendMessage): Message {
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
    reactions: [],
    isRead: msg.is_read,
    readAt: msg.read_at,
    isEdited: msg.is_edited,
    editedAt: msg.edited_at,
  }
}

// ── Types (aligned with backend schemas) ─────────────────────────────────────

export interface BackendMessage {
  id: string
  chat_id: string
  sender_id: string
  content: string
  attachment_url: string | null
  attachment_type: string | null
  is_read: boolean
  read_at: string | null
  is_edited: boolean
  edited_at: string | null
  created_at: string
  updated_at: string
}

export interface BackendChat {
  id: string
  participant_1_id: string
  participant_2_id: string
  participants?: UserPublic[]
  last_message: BackendMessage | null
  unread_count: number
  created_at: string
  last_message_at: string | null
}

export interface ChatsListResponse {
  total: number
  items: BackendChat[]
}

export interface MessagesListResponse {
  total: number
  items: BackendMessage[]
}

// ── Mapper function ──────────────────────────────────────────────────────────

export function mapBackendChat(chat: BackendChat): Chat {
  const participants = (chat.participants || []).map((p: any) => ({
    id: p.id,
    username: p.username,
    first_name: p.first_name,
    last_name: p.last_name,
    display_name: p.display_name,
    avatar_url: p.avatar_url,
    bio: p.bio,
    status_text: p.status_text,
    public_key: p.public_key,
    last_seen: p.last_seen,
    is_active: p.is_active,
    is_online: p.is_online || false,
  }))

  return {
    id: chat.id,
    name: undefined,
    type: 'direct',
    participants,
    lastMessage: chat.last_message ? mapMessage(chat.last_message) : null,
    unreadCount: chat.unread_count || 0,
    createdAt: chat.created_at,
    updatedAt: chat.last_message_at || chat.created_at,
    lastMessageAt: chat.last_message_at,
  }
}

// ── Chat list ─────────────────────────────────────────────────────────────────

export const chatsApi = {
  /**
   * GET /chats/list
   * Returns all chats for the current user.
   */
  getChats: async (limit = 50, offset = 0): Promise<Chat[]> => {
    const { data } = await apiClient.get<ChatsListResponse>('/chats/list', {
      params: { limit, offset },
    })
    return data.items.map(mapBackendChat)
  },

  /**
   * GET /chats/messages/{chat_id}
   */
  getMessages: async (chatId: string, limit = 50, offset = 0): Promise<MessagesListResponse> => {
    const { data } = await apiClient.get<MessagesListResponse>(`/chats/messages/${chatId}`, {
      params: { limit, offset },
    })
    return data
  },

  /**
   * POST /chats/message/send
   */
  sendMessage: async (
    recipientId: string,
    content: string,
    attachmentUrl?: string,
    attachmentType?: string,
  ): Promise<{ message: BackendMessage }> => {
    const { data } = await apiClient.post('/chats/message/send', {
      recipient_id: recipientId,
      content,
      attachment_url: attachmentUrl ?? null,
      attachment_type: attachmentType ?? null,
    })
    return data
  },

  /**
   * POST /chats/message/read
   */
  markMessageRead: async (messageId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/chats/message/read', {
      message_id: messageId,
    })
    return data
  },

  /**
   * PUT /chats/message/edit
   */
  editMessage: async (messageId: string, content: string): Promise<{ message: BackendMessage }> => {
    const { data } = await apiClient.put('/chats/message/edit', {
      message_id: messageId,
      content,
    })
    return data
  },

  /**
   * DELETE /chats/message/delete
   */
  deleteMessage: async (messageId: string): Promise<{ message: string; success: boolean }> => {
    const { data } = await apiClient.delete('/chats/message/delete', {
      data: { message_id: messageId },
    })
    return data
  },

  /**
   * POST /chats/message/react
   */
  reactToMessage: async (messageId: string, emoji: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/chats/message/react', {
      message_id: messageId,
      emoji,
    })
    return data
  },

  /**
   * Simulates fetching a single chat by ID
   */
  getChatById: async (chatId: string): Promise<Chat> => {
    const chats = await chatsApi.getChats()
    const chat = chats.find((c) => c.id === chatId)
    if (!chat) {
      throw new Error('Chat not found')
    }
    return chat
  },

  /**
   * POST /chats/create/{recipient_id}
   */
  createDirectChat: async (userId: string): Promise<Chat> => {
    const { data } = await apiClient.post<BackendChat>(`/chats/create/${userId}`)
    return mapBackendChat(data)
  },

  /**
   * Simulates group creation fallback
   */
  createGroupChat: async (data: { name: string; members: string[] }): Promise<Chat> => {
    return {
      id: `chat_${Date.now()}`,
      name: data.name,
      type: 'group',
      participants: [],
      unreadCount: 0,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    }
  },

  /**
   * Dummy update fallback
   */
  updateChat: async (chatId: string, data: Partial<Chat>): Promise<Chat> => {
    return { id: chatId } as Chat
  },

  /**
   * Dummy delete fallback
   */
  deleteChat: async (chatId: string): Promise<{ message: string }> => {
    return { message: 'Chat deleted' }
  },

  /**
   * Alias for reactToMessage — POST /chats/message/react
   */
  addReaction: async (messageId: string, emoji: string): Promise<{ message: string }> => {
    return chatsApi.reactToMessage(messageId, emoji)
  },

  /**
   * DELETE /chats/clear/{chat_id} — delete ALL messages in a chat
   */
  clearChat: async (chatId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.delete(`/chats/clear/${chatId}`)
    return data
  },

  /**
   * POST /chats/archive — archive or unarchive a chat
   */
  archiveChat: async (chatId: string, archived: boolean): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/chats/archive', { chat_id: chatId, archived })
    return data
  },

  /**
   * POST /chats/block — block or unblock a user
   */
  blockUser: async (userId: string, blocked: boolean): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/chats/block', { user_id: userId, blocked })
    return data
  },
}

export default chatsApi
