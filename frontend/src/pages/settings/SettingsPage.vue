<template>
  <div class="max-w-2xl mx-auto animate-fade-in">
    <div class="mb-8 flex items-center gap-3">
      <Icon name="Settings" size="32" class="text-blue-600 dark:text-blue-400" />
      <h1 class="text-3xl font-bold text-gray-900 dark:text-gray-100">Settings</h1>
    </div>

    <div class="space-y-4">
      <!-- Theme Settings -->
      <div class="block p-6 bg-white dark:bg-gray-800 rounded-2xl hover:shadow-md transition-smooth animate-slide-up">
        <div class="flex items-center justify-between">
          <div class="flex items-center gap-3">
            <Icon :name="currentTheme === 'dark' ? 'Moon' : 'Sun'" size="24" class="text-blue-600 dark:text-blue-400" />
            <div>
              <h3 class="font-semibold text-gray-900 dark:text-gray-100">Theme</h3>
              <p class="text-sm text-gray-600 dark:text-gray-400">Switch between light and dark mode</p>
            </div>
          </div>
          <button
            @click="toggleTheme"
            :class="[
              'relative inline-flex items-center h-8 w-14 rounded-full transition-smooth',
              currentTheme === 'dark' ? 'bg-blue-600' : 'bg-gray-300'
            ]"
          >
            <span
              :class="[
                'inline-block h-6 w-6 transform rounded-full bg-white transition-transform',
                currentTheme === 'dark' ? 'translate-x-7' : 'translate-x-1'
              ]"
            />
          </button>
        </div>
        <div class="mt-3 flex items-center gap-2 text-xs text-gray-500 dark:text-gray-400">
          <span>Current: <span class="font-medium capitalize">{{ currentTheme }}</span></span>
        </div>
      </div>

      <!-- Profile Settings -->
      <router-link
        to="/settings/profile"
        class="block p-6 bg-white dark:bg-gray-800 rounded-2xl hover:shadow-md transition-smooth animate-slide-up"
        style="animation-delay: 50ms"
      >
        <div class="flex items-start gap-4">
          <Icon name="User" size="24" class="text-blue-600 dark:text-blue-400 mt-1" />
          <div class="flex-1">
            <h3 class="font-semibold text-gray-900 dark:text-gray-100">Profile Settings</h3>
            <p class="text-sm text-gray-600 dark:text-gray-400">Update your name, avatar, and bio</p>
          </div>
          <Icon name="ChevronRight" size="20" class="text-gray-400 dark:text-gray-500 mt-1" />
        </div>
      </router-link>

      <!-- Security Settings -->
      <router-link
        to="/settings/security"
        class="block p-6 bg-white dark:bg-gray-800 rounded-2xl hover:shadow-md transition-smooth animate-slide-up"
        style="animation-delay: 100ms"
      >
        <div class="flex items-start gap-4">
          <Icon name="Lock" size="24" class="text-blue-600 dark:text-blue-400 mt-1" />
          <div class="flex-1">
            <h3 class="font-semibold text-gray-900 dark:text-gray-100">Security</h3>
            <p class="text-sm text-gray-600 dark:text-gray-400">Manage password and authentication</p>
          </div>
          <Icon name="ChevronRight" size="20" class="text-gray-400 dark:text-gray-500 mt-1" />
        </div>
      </router-link>

      <!-- Privacy Settings -->
      <router-link
        to="/settings/privacy"
        class="block p-6 bg-white dark:bg-gray-800 rounded-2xl hover:shadow-md transition-smooth animate-slide-up"
        style="animation-delay: 150ms"
      >
        <div class="flex items-start gap-4">
          <Icon name="Shield" size="24" class="text-blue-600 dark:text-blue-400 mt-1" />
          <div class="flex-1">
            <h3 class="font-semibold text-gray-900 dark:text-gray-100">Privacy</h3>
            <p class="text-sm text-gray-600 dark:text-gray-400">Control who can contact you</p>
          </div>
          <Icon name="ChevronRight" size="20" class="text-gray-400 dark:text-gray-500 mt-1" />
        </div>
      </router-link>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useTheme } from '@/composables/useTheme'
import Icon from '@/components/ui/Icon.vue'

const { currentTheme, toggleTheme } = useTheme()
</script>

<style scoped>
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

.animate-slide-up {
  animation: slideInUp 0.3s ease-out forwards;
}
</style>
