<template>
  <div class="max-w-4xl mx-auto p-6 animate-fade-in">
    <h1 class="text-3xl font-bold mb-8 flex items-center gap-2">
      <Icon name="Users" size="32" class="text-blue-600 dark:text-blue-400" />
      My Friends
    </h1>

    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <div v-if="friendStore.friends.length === 0" class="col-span-full text-center text-gray-500 dark:text-gray-400 py-16 bg-white dark:bg-gray-800 rounded-2xl border border-gray-250 dark:border-gray-700/50">
        <Icon name="Users" size="48" class="mx-auto text-gray-300 dark:text-gray-600 mb-3" />
        <p>No friends yet</p>
      </div>

      <div
        v-for="friend in friendStore.friends"
        :key="friend.id"
        class="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl p-5 shadow-sm hover:shadow-md transition-smooth"
      >
        <div class="flex items-center gap-3 mb-4">
          <img
            :src="getAvatarUrl(friend.user)"
            :alt="getDisplayName(friend.user)"
            class="w-12 h-12 rounded-full object-cover"
          />
          <div class="flex-1">
            <h3 class="font-semibold text-gray-900 dark:text-gray-100">{{ getDisplayName(friend.user) }}</h3>
            <p :class="[
              'text-xs font-medium flex items-center gap-1 mt-0.5',
              friend.user.is_active ? 'text-green-600 dark:text-green-400' : 'text-gray-500'
            ]">
              <span class="w-1.5 h-1.5 rounded-full" :class="friend.user.is_active ? 'bg-green-500' : 'bg-gray-450'" />
              {{ friend.user.is_active ? 'Active' : 'Offline' }}
            </p>
          </div>
        </div>

        <div class="flex gap-2 mt-4">
          <button
            @click="startChat(friend.user.id)"
            class="flex-1 px-3 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg text-sm font-medium transition-smooth"
          >
            Message
          </button>
          <button
            @click="friendStore.removeFriend(friend.id)"
            class="flex-1 px-3 py-2 bg-red-50 hover:bg-red-100 dark:bg-red-950/20 dark:hover:bg-red-950/40 text-red-600 dark:text-red-400 rounded-lg text-sm font-medium transition-smooth"
          >
            Remove
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useFriendStore } from '@/stores/friend'
import { useChatStore } from '@/stores/chat'
import Icon from '@/components/ui/Icon.vue'
import type { UserPublic } from '@/types'

const router = useRouter()
const friendStore = useFriendStore()
const chatStore = useChatStore()

const getDisplayName = (user: UserPublic) => {
  return user.display_name || user.username
}

const getAvatarUrl = (user: UserPublic) => {
  if (!user) return ''
  const avatarUrl = user.avatar_url
  if (avatarUrl) {
    if (avatarUrl.startsWith('http://') || avatarUrl.startsWith('https://')) {
      return avatarUrl
    }
    const origin = import.meta.env.VITE_API_BASE_URL 
      ? new URL(import.meta.env.VITE_API_BASE_URL).origin 
      : 'http://localhost:8000'
    return `${origin}${avatarUrl}`
  }
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(getDisplayName(user))}&background=random`
}

const startChat = async (userId: string) => {
  try {
    await chatStore.createDirectChat(userId)
    router.push('/dashboard')
  } catch (err) {
    console.error('Failed to start chat:', err)
  }
}

onMounted(async () => {
  await friendStore.loadFriends()
})
</script>
