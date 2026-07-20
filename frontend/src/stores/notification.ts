import { defineStore } from 'pinia'
import { ref } from 'vue'
import { notificationsApi } from '@/services/api/notifications'
import type { Notification } from '@/types'

export const useNotificationStore = defineStore('notification', () => {
  const notifications = ref<Notification[]>([])
  const isLoading = ref(false)
  const error = ref<string | null>(null)
  const unreadCount = ref(0)

  const loadNotifications = async (limit?: number, unreadOnly: boolean = false) => {
    isLoading.value = true
    error.value = null

    try {
      const data = await notificationsApi.getNotifications(limit, unreadOnly)
      notifications.value = data
      updateUnreadCount()
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to load notifications'
    } finally {
      isLoading.value = false
    }
  }

  const markAsRead = async (notificationId: string) => {
    try {
      await notificationsApi.markAsRead(notificationId)
      const notification = notifications.value.find((n) => n.id === notificationId)
      if (notification) {
        notification.isRead = true
      }
      updateUnreadCount()
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to mark as read'
      throw err
    }
  }

  const markAllAsRead = async () => {
    try {
      await notificationsApi.markAllAsRead()
      notifications.value.forEach((n) => {
        n.isRead = true
      })
      updateUnreadCount()
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to mark all as read'
      throw err
    }
  }

  const deleteNotification = async (notificationId: string) => {
    try {
      await notificationsApi.deleteNotification(notificationId)
      notifications.value = notifications.value.filter((n) => n.id !== notificationId)
      updateUnreadCount()
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to delete notification'
      throw err
    }
  }

  const addNotification = (notification: Notification) => {
    notifications.value.unshift(notification)
    updateUnreadCount()
  }

  const updateUnreadCount = () => {
    unreadCount.value = notifications.value.filter((n) => !n.isRead).length
  }

  const clearError = () => {
    error.value = null
  }

  return {
    notifications,
    isLoading,
    error,
    unreadCount,
    loadNotifications,
    markAsRead,
    markAllAsRead,
    deleteNotification,
    addNotification,
    updateUnreadCount,
    clearError,
  }
})
