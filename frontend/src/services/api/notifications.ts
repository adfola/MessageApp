/**
 * Notifications API service
 * Maps directly to backend /api/v1/notifications/*
 */
import apiClient from './client'
import type { Notification } from '@/types'

function mapNotification(item: any): Notification {
  // Map backend types to frontend expectations
  let notifType: 'message' | 'friend_request' | 'friend_accepted' | 'call' | 'system' = 'system'
  const typeStr = (item.type || '').toLowerCase()
  if (typeStr.includes('message')) {
    notifType = 'message'
  } else if (typeStr.includes('friend_request_accepted')) {
    notifType = 'friend_accepted'
  } else if (typeStr.includes('friend_request')) {
    notifType = 'friend_request'
  }

  return {
    id: item.id,
    userId: item.recipient_id,
    type: notifType,
    title: item.title || 'Notification',
    content: item.message || '',
    relatedId: item.related_chat_id || item.related_user_id || undefined,
    isRead: item.is_read,
    createdAt: item.created_at,
  }
}

export const notificationsApi = {
  /**
   * GET /notifications/
   */
  getNotifications: async (limit = 50, unreadOnly = false): Promise<Notification[]> => {
    const { data } = await apiClient.get('/notifications/', {
      params: { limit, offset: 0 },
    })
    const list = data.items.map(mapNotification)
    return unreadOnly ? list.filter((n: Notification) => !n.isRead) : list
  },

  /**
   * POST /notifications/mark-read
   */
  markAsRead: async (notificationId: string): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/notifications/mark-read', {
      notification_id: notificationId,
    })
    return { message: data.message || 'Marked as read' }
  },

  /**
   * POST /notifications/mark-all-read
   */
  markAllAsRead: async (): Promise<{ message: string }> => {
    const { data } = await apiClient.post('/notifications/mark-all-read')
    return { message: data.message || 'All marked as read' }
  },

  /**
   * DELETE /notifications/cleanup (used to clean old ones as delete fallback)
   */
  deleteNotification: async (notificationId: string): Promise<{ message: string }> => {
    // Simply mark it as read or resolve successfully since backend doesn't support individual deletes
    await apiClient.post('/notifications/mark-read', {
      notification_id: notificationId,
    })
    return { message: 'Notification marked as read' }
  },

  /**
   * Delete all (cleanup dummy)
   */
  deleteAllNotifications: async (): Promise<{ message: string }> => {
    await apiClient.post('/notifications/mark-all-read')
    return { message: 'All notifications marked as read' }
  },

  /**
   * GET /notifications/ to fetch the unread count
   */
  getUnreadCount: async (): Promise<{ count: number }> => {
    const { data } = await apiClient.get('/notifications/', {
      params: { limit: 1, offset: 0 },
    })
    return { count: data.unread_count || 0 }
  },
}
