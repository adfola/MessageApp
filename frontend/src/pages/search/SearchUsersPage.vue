<template>
  <div class="p-6 animate-fade-in">
    <div class="max-w-4xl mx-auto">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2 flex items-center gap-2">
          <Icon name="Search" size="32" class="text-blue-600 dark:text-blue-400" />
          Find Users
        </h1>
        <p class="text-gray-600 dark:text-gray-400">Search and connect with other users</p>
      </div>

      <!-- Search Box -->
      <div class="mb-8 animate-slide-up">
        <div class="flex gap-3">
          <div class="flex-1 relative">
            <Icon name="Search" size="20" class="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400 dark:text-gray-500" />
            <input
              v-model="searchQuery"
              type="text"
              placeholder="Search by name or username..."
              class="w-full pl-12 pr-4 py-3 bg-white dark:bg-gray-800 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 text-gray-900 dark:text-gray-100 placeholder-gray-500 dark:placeholder-gray-400 transition-smooth shadow-lg"
              @keyup.enter="performSearch"
            />
          </div>
          <button
            @click="performSearch"
            :disabled="!searchQuery.trim() || isLoading"
            class="px-6 py-3 bg-gradient-to-r from-blue-600 to-blue-500 text-white rounded-xl font-medium hover:shadow-lg disabled:opacity-50 transition-smooth flex items-center gap-2"
          >
            <Icon name="Send" size="18" />
            <span class="hidden sm:inline">Search</span>
          </button>
        </div>
      </div>

      <!-- Loading State -->
      <div v-if="isLoading" class="flex justify-center items-center py-16">
        <div class="flex flex-col items-center gap-4">
          <div class="w-12 h-12 border-4 border-blue-200 dark:border-blue-900 border-t-blue-600 dark:border-t-blue-400 rounded-full animate-spin" />
          <p class="text-gray-600 dark:text-gray-400">Searching users...</p>
        </div>
      </div>

      <!-- Results Grid -->
      <div v-else-if="results.length > 0" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div
          v-for="(user, idx) in results"
          :key="user.id"
          class="bg-white dark:bg-gray-800 rounded-2xl p-6 hover:shadow-xl transition-smooth animate-scale-in border border-gray-200 dark:border-gray-700"
          :style="{ 'animation-delay': `${idx * 50}ms` }"
        >
          <!-- Avatar & Status -->
          <div class="flex flex-col items-center mb-4">
            <div class="relative mb-3">
              <img
                :src="getAvatarUrl(user)"
                :alt="getDisplayName(user)"
                class="w-16 h-16 rounded-full object-cover shadow-lg"
              />
              <div
                :class="[
                  'absolute bottom-0 right-0 w-4 h-4 rounded-full border-2 border-white dark:border-gray-800',
                  user.is_online ? 'bg-green-500' : 'bg-gray-400'
                ]"
              />
            </div>
            <h3 class="text-lg font-bold text-gray-900 dark:text-gray-100 text-center">{{ getDisplayName(user) }}</h3>
            <p class="text-sm text-gray-600 dark:text-gray-400">@{{ user.username }}</p>
          </div>

          <!-- Status Badge -->
          <div class="flex justify-center mb-4">
            <span :class="[
              'inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium',
              user.is_online
                ? 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400'
                : 'bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-400'
            ]">
              <span :class="['w-2 h-2 rounded-full', user.is_online ? 'bg-green-500' : 'bg-gray-400']" />
              {{ user.is_online ? 'Active' : 'Offline' }}
            </span>
          </div>

          <!-- Actions -->
          <div class="flex flex-col gap-2">
            <template v-if="user.is_friend">
              <button
                @click="sendMessage(user.id)"
                class="w-full flex items-center justify-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-blue-500 text-white rounded-lg text-sm font-medium hover:shadow-lg transition-smooth"
              >
                <Icon name="Send" size="16" />
                Message (Friends)
              </button>
            </template>
            <template v-else-if="user.has_pending_request">
              <button
                @click="cancelFriendRequest(user)"
                class="w-full flex items-center justify-center gap-2 px-4 py-2 bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-400 rounded-lg text-sm font-medium hover:bg-red-200 dark:hover:bg-red-900/50 transition-smooth"
              >
                <Icon name="UserX" size="16" />
                Cancel Request
              </button>
            </template>
            <template v-else>
              <button
                @click="sendFriendRequest(user)"
                class="w-full flex items-center justify-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100 rounded-lg text-sm font-medium hover:bg-gray-200 dark:hover:bg-gray-600 transition-smooth"
              >
                <Icon name="UserPlus" size="16" />
                Add Friend
              </button>
            </template>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else-if="searched && results.length === 0" class="flex flex-col items-center justify-center py-16">
        <Icon name="UserSearch" size="64" class="text-gray-300 dark:text-gray-600 mb-4" />
        <h3 class="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-2">No users found</h3>
        <p class="text-gray-600 dark:text-gray-400">Try searching with a different query</p>
      </div>

      <!-- Initial State -->
      <div v-else class="flex flex-col items-center justify-center py-16">
        <Icon name="Search" size="64" class="text-gray-300 dark:text-gray-600 mb-4" />
        <h3 class="text-xl font-semibold text-gray-900 dark:text-gray-100 mb-2">Search for users</h3>
        <p class="text-gray-600 dark:text-gray-400">Enter a name or username to get started</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useChatStore } from '@/stores/chat'
import { useFriendStore } from '@/stores/friend'
import { friendsApi } from '@/services/api/friends'
import { useAlert } from '@/composables/useAlert'
import Icon from '@/components/ui/Icon.vue'

const router = useRouter()
const chatStore = useChatStore()
const friendStore = useFriendStore()
const { showAlert } = useAlert()

const searchQuery = ref('')
const results = ref<any[]>([])
const isLoading = ref(false)
const searched = ref(false)

const getDisplayName = (user: any) => {
  return user.first_name && user.last_name
    ? `${user.first_name} ${user.last_name}`.trim()
    : user.username
}

const getAvatarUrl = (user: any) => {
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

const performSearch = async () => {
  if (!searchQuery.value.trim()) return

  isLoading.value = true
  try {
    const res = await friendsApi.searchUsers(searchQuery.value)
    results.value = res.items
    searched.value = true
  } catch (err) {
    console.error('Search failed:', err)
    results.value = []
    showAlert('Search Failed', err instanceof Error ? err.message : 'Failed to search users', 'error')
  } finally {
    isLoading.value = false
  }
}

const sendMessage = async (userId: string) => {
  try {
    await chatStore.createDirectChat(userId)
    router.push('/dashboard')
  } catch (err) {
    console.error('Failed to create chat:', err)
    showAlert('Chat Error', 'Could not open chat conversation', 'error')
  }
}

const sendFriendRequest = async (user: any) => {
  try {
    const req = await friendStore.sendFriendRequest(user.id)
    user.has_pending_request = true
    user.friend_request_id = req.id
    showAlert('Request Sent', `Friend request sent to ${getDisplayName(user)}`, 'success')
  } catch (err) {
    console.error('Failed to send friend request:', err)
    showAlert('Request Failed', err instanceof Error ? err.message : 'Could not send request', 'error')
  }
}

const cancelFriendRequest = async (user: any) => {
  if (!user.friend_request_id) return
  try {
    await friendStore.cancelFriendRequest(user.friend_request_id)
    user.has_pending_request = false
    user.friend_request_id = null
    showAlert('Request Cancelled', `Friend request to ${getDisplayName(user)} cancelled`, 'info')
  } catch (err) {
    console.error('Failed to cancel friend request:', err)
    showAlert('Cancel Failed', err instanceof Error ? err.message : 'Could not cancel request', 'error')
  }
}
</script>

<style scoped>
@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes slideInUp {
  from {
    transform: translateY(20px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

@keyframes scaleIn {
  from {
    transform: scale(0.95);
    opacity: 0;
  }
  to {
    transform: scale(1);
    opacity: 1;
  }
}

.animate-fade-in {
  animation: fadeIn 0.3s ease-in;
}

.animate-slide-up {
  animation: slideInUp 0.3s ease-out;
}

.animate-scale-in {
  animation: scaleIn 0.3s ease-out forwards;
  opacity: 0;
}
</style>
