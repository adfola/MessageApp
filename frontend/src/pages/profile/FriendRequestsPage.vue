<template>
  <div class="max-w-4xl mx-auto p-6 animate-fade-in">
    <h1 class="text-3xl font-bold mb-8 flex items-center gap-2">
      <Icon name="UserPlus" :size="32" class="text-blue-600 dark:text-blue-400" />
      Friend Requests
    </h1>

    <div class="space-y-4">
      <div v-if="friendStore.friendRequests.length === 0" class="text-center text-gray-500 dark:text-gray-400 py-16 bg-white dark:bg-gray-800 rounded-2xl border border-gray-250 dark:border-gray-700/50">
        <Icon name="UserPlus" :size="48" class="mx-auto text-gray-300 dark:text-gray-600 mb-3" />
        <p>No friend requests</p>
      </div>

      <div
        v-for="request in friendStore.friendRequests"
        :key="request.id"
        class="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-2xl p-4 flex items-center justify-between shadow-sm hover:shadow-md transition-smooth"
      >
        <div class="flex items-center gap-4">
          <img
            :src="getAvatarUrl(request.from)"
            :alt="getDisplayName(request.from)"
            class="w-12 h-12 rounded-full object-cover"
          />
          <div>
            <h3 class="font-semibold text-gray-900 dark:text-gray-100">{{ getDisplayName(request.from) }}</h3>
            <p class="text-sm text-gray-500 dark:text-gray-450">@{{ request.from.username }}</p>
          </div>
        </div>

        <div class="flex gap-2">
          <button
            @click="friendStore.acceptFriendRequest(request.id)"
            class="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg text-sm font-medium transition-smooth"
          >
            Accept
          </button>
          <button
            @click="friendStore.rejectFriendRequest(request.id)"
            class="px-4 py-2 bg-red-50 hover:bg-red-100 dark:bg-red-950/20 dark:hover:bg-red-950/40 text-red-600 dark:text-red-400 rounded-lg text-sm font-medium transition-smooth"
          >
            Reject
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useFriendStore } from '@/stores/friend'
import Icon from '@/components/ui/Icon.vue'
import type { UserPublic } from '@/types'

const friendStore = useFriendStore()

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

onMounted(async () => {
  await friendStore.loadFriendRequests()
})
</script>
