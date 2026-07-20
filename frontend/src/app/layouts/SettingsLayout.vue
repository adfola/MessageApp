<template>
  <div class="min-h-screen bg-gray-50 dark:bg-gray-900">
    <div class="max-w-7xl mx-auto">
      <div class="flex h-screen">
        <!-- Sidebar -->
        <aside class="w-64 bg-white dark:bg-gray-800 shadow-lg flex flex-col transition-smooth border-r border-gray-200 dark:border-gray-700">
          <!-- Header -->
          <div class="p-6 bg-gradient-to-r from-blue-600 to-blue-500">
            <router-link to="/dashboard" class="flex items-center gap-2">
              <div class="w-10 h-10 bg-white rounded-lg flex items-center justify-center shadow-lg">
                <Icon name="ArrowLeft" size="20" class="text-blue-600" />
              </div>
              <span class="font-bold text-lg text-white">SecureChat</span>
            </router-link>
          </div>

          <!-- Navigation -->
          <nav class="flex-1 px-4 py-6 space-y-2">
            <router-link
              to="/settings"
              :class="[
                'flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-smooth',
                $route.path === '/settings'
                  ? 'bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-lg'
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              ]"
            >
              <Icon name="Settings" size="20" />
              Settings
            </router-link>

            <router-link
              to="/settings/profile"
              :class="[
                'flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-smooth',
                $route.path === '/settings/profile'
                  ? 'bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-lg'
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              ]"
            >
              <Icon name="User" size="20" />
              Profile
            </router-link>

            <router-link
              to="/settings/security"
              :class="[
                'flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-smooth',
                $route.path === '/settings/security'
                  ? 'bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-lg'
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              ]"
            >
              <Icon name="Lock" size="20" />
              Security
            </router-link>

            <router-link
              to="/settings/privacy"
              :class="[
                'flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-smooth',
                $route.path === '/settings/privacy'
                  ? 'bg-gradient-to-r from-blue-600 to-blue-500 text-white shadow-lg'
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              ]"
            >
              <Icon name="Shield" size="20" />
              Privacy
            </router-link>
          </nav>

          <!-- Footer -->
          <div class="p-4 border-t border-gray-200 dark:border-gray-700">
            <button
              @click="handleBack"
              class="w-full flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-blue-600 to-blue-500 text-white rounded-xl font-medium hover:shadow-lg transition-smooth"
            >
              <Icon name="ArrowLeft" size="18" />
              Back to Chat
            </button>
          </div>
        </aside>

        <!-- Content -->
        <main class="flex-1 overflow-y-auto">
          <router-view />
        </main>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import Icon from '@/components/ui/Icon.vue'

const router = useRouter()

const handleBack = () => {
  router.push('/dashboard')
}
</script>

