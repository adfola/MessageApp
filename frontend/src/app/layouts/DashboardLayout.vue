<template>
  <div class="flex h-screen flex-col md:flex-row bg-slate-950 text-slate-100 overflow-hidden">
    <!-- Sidebar (Desktop/Tablet only) -->
    <aside
      class="hidden md:flex flex-col overflow-hidden border-r border-white/10 bg-slate-900/95 shadow-2xl transition-all duration-300"
      :class="sidebarCollapsed ? 'w-20' : 'w-72'"
    >
      <!-- Header -->
      <div class="flex items-center justify-between px-4 py-4">
        <div class="flex items-center gap-3">
          <div class="flex h-10 w-10 items-center justify-center rounded-2xl bg-gradient-to-br from-sky-500 to-blue-600 shadow-lg">
            <Icon name="MessageSquare" size="22" class="text-white" />
          </div>
          <div v-if="!sidebarCollapsed">
            <h1 class="text-lg font-semibold text-white">SecureChat</h1>
            <p class="text-xs text-slate-400">Private & Secure</p>
          </div>
        </div>
        <button class="rounded-lg p-2 text-slate-400 hover:bg-white/10 hover:text-white" @click="toggleSidebar">
          <Icon :name="sidebarCollapsed ? 'PanelRightOpen' : 'PanelLeftOpen'" size="18" />
        </button>
      </div>

      <!-- User Info -->
      <div v-if="authStore.user" class="border-b border-white/10 px-4 py-4">
        <div class="flex items-center gap-3">
          <img
            :src="userAvatar"
            :alt="userDisplayName"
            class="h-10 w-10 rounded-full object-cover shadow-md"
          />
          <div v-if="!sidebarCollapsed" class="flex-1 min-w-0">
            <p class="truncate text-sm font-semibold text-white">
              {{ userDisplayName }}
            </p>
            <p class="flex items-center gap-1 text-xs text-emerald-400">
              <span class="inline-block h-2 w-2 rounded-full bg-emerald-500" />
              Online
            </p>
          </div>
        </div>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        <router-link
          v-for="link in navLinks"
          :key="link.to"
          :to="link.to"
          :class="[
            'flex items-center gap-3 rounded-2xl px-3 py-3 text-sm font-medium transition-all',
            $route.path === link.to
              ? 'bg-sky-500/20 text-sky-300 shadow-inner'
              : 'text-slate-300 hover:bg-white/10 hover:text-white'
          ]"
        >
          <Icon :name="link.icon" size="20" />
          <span v-if="!sidebarCollapsed">{{ link.label }}</span>
          <span
            v-if="link.badge && link.badge > 0"
            class="ml-auto bg-red-500 text-white text-xs font-bold rounded-full px-2 py-0.5 animate-pulse"
          >
            {{ link.badge > 99 ? '99+' : link.badge }}
          </span>
        </router-link>
      </nav>

      <!-- Footer -->
      <div class="space-y-2 border-t border-white/10 p-4">
        <router-link
          to="/settings"
          class="flex items-center gap-3 rounded-2xl px-3 py-3 text-sm font-medium text-slate-300 transition-all hover:bg-white/10 hover:text-white"
        >
          <Icon name="Settings" size="20" />
          Settings
        </router-link>
        <button
          @click="handleLogout"
          class="flex w-full items-center gap-3 rounded-2xl px-3 py-3 text-sm font-medium text-rose-400 transition-all hover:bg-rose-500/10"
        >
          <Icon name="LogOut" size="20" />
          Logout
        </button>
      </div>
    </aside>

    <!-- Main Content -->
    <div class="flex flex-1 flex-col overflow-hidden bg-slate-950">
      <!-- Top Bar (Hidden for ChatDashboard) -->
      <header v-if="$route.name !== 'ChatDashboard'" class="border-b border-white/10 bg-slate-900/80 px-4 py-4 sm:px-6">
        <div class="flex items-center justify-between">
          <h2 class="flex items-center gap-2 text-xl font-semibold text-white">
            <Icon name="MessageSquare" size="24" class="text-sky-400" />
            Messages
          </h2>
          <div class="flex items-center gap-2 sm:gap-4">
            <!-- Notifications -->
            <router-link
              to="/dashboard/notifications"
              class="relative rounded-lg p-2 text-slate-400 transition-all hover:bg-white/10 hover:text-white"
              title="Notifications"
            >
              <Icon name="Bell" size="24" />
              <span v-if="notificationCount > 0" class="absolute top-1 right-1 w-5 h-5 bg-red-500 text-white text-xs font-bold rounded-full flex items-center justify-center">
                {{ notificationCount > 9 ? '9+' : notificationCount }}
              </span>
            </router-link>

            <!-- Search Users -->
            <router-link
              to="/dashboard/search"
              class="p-2 text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-smooth"
              title="Search Users"
            >
              <Icon name="Search" size="24" />
            </router-link>

            <!-- Theme Toggle -->
            <button
              @click="toggleTheme"
              class="p-2 text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-smooth"
              :title="`Switch to ${currentTheme === 'dark' ? 'light' : 'dark'} mode`"
            >
              <Icon :name="currentTheme === 'dark' ? 'Sun' : 'Moon'" size="24" />
            </button>
          </div>
        </div>
      </header>

      <!-- Content Area -->
      <div class="flex-1 overflow-hidden">
        <router-view />
      </div>

      <!-- Bottom Tab Bar (Mobile Only) -->
      <nav class="md:hidden border-t border-white/10 bg-slate-900/95 flex justify-around items-center py-2 z-10 px-4">
        <router-link
          v-for="link in navLinks"
          :key="link.to"
          :to="link.to"
          class="flex flex-col items-center gap-1 text-slate-400 hover:text-white transition-all text-xs font-medium"
          active-class="text-sky-400"
        >
          <div class="relative">
            <Icon :name="link.icon" size="24" />
            <span
              v-if="link.badge && link.badge > 0"
              class="absolute -top-1 -right-2 bg-red-500 text-white text-[9px] font-bold rounded-full w-4 h-4 flex items-center justify-center animate-pulse"
            >
              {{ link.badge > 99 ? '99+' : link.badge }}
            </span>
          </div>
          <span>{{ link.label }}</span>
        </router-link>
        <router-link
          to="/settings"
          class="flex flex-col items-center gap-1 text-slate-400 hover:text-white transition-all text-xs font-medium"
          active-class="text-sky-400"
        >
          <Icon name="Settings" size="24" />
          <span>Settings</span>
        </router-link>
      </nav>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth.store'
import { useChatStore } from '@/stores/chat'
import { useNotificationStore } from '@/stores/notification'
import { useTheme } from '@/composables/useTheme'
import Icon from '@/components/ui/Icon.vue'

const router = useRouter()
const authStore = useAuthStore()
const chatStore = useChatStore()
const notificationStore = useNotificationStore()
const { currentTheme, toggleTheme } = useTheme()
const sidebarCollapsed = ref(false)

const userDisplayName = computed(() => {
  if (!authStore.user) return ''
  return authStore.user.display_name || authStore.user.username
})

const userAvatar = computed(() => {
  if (!authStore.user) return ''
  const avatarUrl = authStore.user.avatar_url
  if (avatarUrl) {
    if (avatarUrl.startsWith('http://') || avatarUrl.startsWith('https://')) {
      return avatarUrl
    }
    const origin = import.meta.env.VITE_API_BASE_URL 
      ? new URL(import.meta.env.VITE_API_BASE_URL).origin 
      : 'http://localhost:8000'
    return `${origin}${avatarUrl}`
  }
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(userDisplayName.value)}&background=random`
})

const navLinks = computed(() => [
  {
    to: '/dashboard',
    label: 'Chat',
    icon: 'MessageSquare',
    badge: chatStore.unreadCount,
  },
  {
    to: '/dashboard/friends',
    label: 'Friends',
    icon: 'Users',
  },
  {
    to: '/dashboard/friend-requests',
    label: 'Requests',
    icon: 'UserPlus',
    badge: 0,
  },
  {
    to: '/dashboard/notifications',
    label: 'Notifications',
    icon: 'Bell',
    badge: notificationStore.unreadCount,
  },
])

const notificationCount = computed(() => {
  return notificationStore.unreadCount
})

const handleLogout = async () => {
  try {
    await authStore.logout()
    router.push('/auth/login')
  } catch (err) {
    console.error('Logout failed:', err)
  }
}

const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}
</script>
