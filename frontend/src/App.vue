<template>
  <div id="app" class="min-h-screen bg-slate-950 text-slate-100 dark-mode-transition">
    <AppAlerts />
    <CustomAlert />
    <router-view />
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useAuthStore } from  './stores/auth.store'
import { useTheme } from '@/composables/useTheme'
import { socketService } from '@/services/websocket/socket'
import { useMessageStore } from '@/stores/message'
import { useChatStore } from '@/stores/chat'
import { useFriendStore } from '@/stores/friend'
import { useNotificationStore } from '@/stores/notification'
import { useAlert } from '@/composables/useAlert'
import { mapMessage } from '@/services/api/messages'
import AppAlerts from '@/components/shared/AppAlerts.vue'
import CustomAlert from '@/components/ui/CustomAlert.vue'

const authStore = useAuthStore()
const { initializeTheme } = useTheme()
const { showAlert } = useAlert()

// Initialize auth from localStorage
authStore.initializeAuth()

onMounted(async () => {
  // Initialize theme
  initializeTheme()

  // Connect WebSocket if authenticated
  if (authStore.isAuthenticated && authStore.token) {
    try {
      await socketService.connect(authStore.token.accessToken)
      
      const messageStore = useMessageStore()
      const chatStore = useChatStore()
      const friendStore = useFriendStore()
      const notificationStore = useNotificationStore()

      // Handle real-time incoming messages
      socketService.on('new_message', (data: any) => {
        const msg = mapMessage(data)
        
        // If we sent this message ourselves, it's already shown optimistically
        // — just replace the pending temp message rather than duplicating
        if (msg.senderId === authStore.user?.id) {
          const msgs = messageStore.messages[msg.chatId]
          if (msgs) {
            // Find and replace the first pending message from us (temp message)
            const pendingIdx = msgs.findIndex((m) => m.isPending && m.senderId === authStore.user?.id)
            if (pendingIdx >= 0) {
              msgs[pendingIdx] = msg
              return
            }
            // Already exists (e.g. two tabs) — skip
            if (msgs.some((m) => m.id === msg.id)) return
          }
        }

        messageStore.addMessage(msg.chatId, msg)
        
        // Update last message metadata in the chat list
        const chat = chatStore.chats.find((c) => c.id === msg.chatId)
        if (chat) {
          chat.lastMessage = msg
          if (msg.senderId !== authStore.user?.id) {
            chat.unreadCount += 1
          }
        }
      })

      // Handle message edits
      socketService.on('message_edited', (data: any) => {
        const msg = mapMessage(data)
        const messages_array = messageStore.messages[msg.chatId] || []
        const index = messages_array.findIndex((m) => m.id === msg.id)
        if (index >= 0) {
          messages_array[index] = msg
        }
      })

      // Handle message deletions
      socketService.on('message_deleted', (data: any) => {
        const { message_id, chat_id } = data
        const messages_array = messageStore.messages[chat_id] || []
        const index = messages_array.findIndex((m) => m.id === message_id)
        if (index >= 0) {
          messages_array.splice(index, 1)
        }
      })

      // Handle friend requests
      socketService.on('friend_request', async (data: any) => {
        await friendStore.loadFriendRequests()
        await notificationStore.loadNotifications()
        showAlert('New Friend Request', `${data.sender.username} sent you a friend request.`, 'info')
      })

      // Handle friend request acceptance
      socketService.on('friend_request_accepted', async (data: any) => {
        await friendStore.loadFriends()
        await friendStore.loadFriendRequests()
        await notificationStore.loadNotifications()
        showAlert('Friend Request Accepted', `${data.accepter.username} accepted your friend request!`, 'success')
      })

      // Handle user online/offline presence updates
      socketService.on('user_online', (data: any) => {
        const friend = friendStore.friends.find((f) => f.id === data.user_id)
        if (friend) {
          friend.user.is_online = true
        }
        chatStore.chats.forEach((chat) => {
          chat.participants.forEach((p) => {
            if (p.id === data.user_id) {
              p.is_online = true
              p.is_active = true
            }
          })
        })
      })

      socketService.on('user_offline', (data: any) => {
        const friend = friendStore.friends.find((f) => f.id === data.user_id)
        if (friend) {
          friend.user.is_online = false
          if (data.last_seen) {
            friend.user.last_seen = data.last_seen
          }
        }
        chatStore.chats.forEach((chat) => {
          chat.participants.forEach((p) => {
            if (p.id === data.user_id) {
              p.is_online = false
              p.is_active = false
              if (data.last_seen) {
                p.last_seen = data.last_seen
              }
            }
          })
        })
      })

      // Handle typing status indications
      socketService.on('typing', (data: any) => {
        const { chat_id, user_id, is_typing } = data
        chatStore.setTyping(chat_id, user_id, is_typing)
      })

      // Handle real-time emoji reactions
      socketService.on('message_reaction', (data: any) => {
        const { message_id, chat_id, user_id, emoji } = data
        const msgs = messageStore.messages[chat_id]
        if (msgs) {
          const msg = msgs.find((m) => m.id === message_id)
          if (msg) {
            if (!msg.reactions) msg.reactions = []
            const existing = msg.reactions.find((r) => r.userId === user_id && r.emoji === emoji)
            if (!existing) {
              msg.reactions.push({
                id: `${user_id}-${emoji}-${Date.now()}`,
                userId: user_id,
                emoji,
                createdAt: new Date().toISOString(),
              })
            }
          }
        }
      })

      // Handle chat cleared (both parties)
      socketService.on('chat_cleared', (data: any) => {
        const { chat_id } = data
        messageStore.clearMessages(chat_id)
        const chat = chatStore.chats.find((c) => c.id === chat_id)
        if (chat) chat.lastMessage = null
      })

      // Handle incoming system/custom notifications
      socketService.on('notification', async () => {
        await notificationStore.loadNotifications()
      })

    } catch (err) {
      console.error('Failed to connect WebSocket:', err)
    }
  }
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

.dark-mode-transition {
  transition: background-color 0.3s ease, color 0.3s ease;
}

html.dark {
  @apply bg-gray-900;
}

html {
  @apply bg-white;
}

body {
  @apply bg-white dark:bg-gray-900 text-gray-900 dark:text-gray-100;
}
</style>
