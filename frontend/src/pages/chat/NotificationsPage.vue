<template>
  <div class="max-w-4xl mx-auto">
    <h1 class="text-3xl font-bold mb-8">Notifications</h1>

    <div class="space-y-4">
      <div v-if="notificationStore.notifications.length === 0" class="text-center text-gray-500 py-8">
        <p>No notifications</p>
      </div>

      <div
        v-for="notification in notificationStore.notifications"
        :key="notification.id"
        :class="[
          'bg-white border border-blue-100 rounded-lg p-4 flex items-start justify-between',
          !notification.isRead ? 'bg-blue-50' : ''
        ]"
      >
        <div class="flex-1">
          <h3 class="font-medium text-gray-900">{{ notification.title }}</h3>
          <p class="text-sm text-gray-600">{{ notification.content }}</p>
          <p class="text-xs text-gray-500 mt-1">
            {{ new Date(notification.createdAt).toLocaleString() }}
          </p>
        </div>

        <div class="flex gap-2 ml-4">
          <button
            v-if="!notification.isRead"
            @click="notificationStore.markAsRead(notification.id)"
            class="text-blue-600 hover:text-blue-700 text-sm font-medium"
          >
            Mark as read
          </button>
          <button
            @click="notificationStore.deleteNotification(notification.id)"
            class="text-red-600 hover:text-red-700 text-sm font-medium"
          >
            Delete
          </button>
        </div>
      </div>

      <div v-if="notificationStore.notifications.some(n => !n.isRead)" class="mt-6">
        <button
          @click="notificationStore.markAllAsRead()"
          class="px-4 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors"
        >
          Mark all as read
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useNotificationStore } from '@/stores/notification'

const notificationStore = useNotificationStore()

onMounted(async () => {
  await notificationStore.loadNotifications()
})
</script>
