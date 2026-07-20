<template>
  <div class="max-w-2xl mx-auto">
    <h1 class="text-3xl font-bold mb-8">Privacy Settings</h1>

    <div class="bg-white border border-blue-100 rounded-lg p-6 space-y-6">
      <!-- Online Status -->
      <div class="flex items-center justify-between pb-6 border-b border-blue-100">
        <div>
          <h3 class="font-medium text-gray-900">Show Online Status</h3>
          <p class="text-sm text-gray-600">Let others see when you're online</p>
        </div>
        <input
          v-model="settings.showOnlineStatus"
          type="checkbox"
          class="h-6 w-6 rounded"
        />
      </div>

      <!-- Last Seen -->
      <div class="flex items-center justify-between pb-6 border-b border-blue-100">
        <div>
          <h3 class="font-medium text-gray-900">Show Last Seen</h3>
          <p class="text-sm text-gray-600">Let others see when you were last active</p>
        </div>
        <input
          v-model="settings.showLastSeen"
          type="checkbox"
          class="h-6 w-6 rounded"
        />
      </div>

      <!-- Read Receipts -->
      <div class="flex items-center justify-between pb-6 border-b border-blue-100">
        <div>
          <h3 class="font-medium text-gray-900">Read Receipts</h3>
          <p class="text-sm text-gray-600">Show when you've read messages</p>
        </div>
        <input
          v-model="settings.readReceipts"
          type="checkbox"
          class="h-6 w-6 rounded"
        />
      </div>

      <!-- Typing Indicator -->
      <div class="flex items-center justify-between pb-6 border-b border-blue-100">
        <div>
          <h3 class="font-medium text-gray-900">Typing Indicator</h3>
          <p class="text-sm text-gray-600">Show when you're typing</p>
        </div>
        <input
          v-model="settings.typingIndicator"
          type="checkbox"
          class="h-6 w-6 rounded"
        />
      </div>

      <!-- Who Can Message Me -->
      <div class="pb-6 border-b border-blue-100">
        <h3 class="font-medium text-gray-900 mb-2">Who Can Message You</h3>
        <div class="space-y-2">
          <label class="flex items-center">
            <input
              v-model="settings.messagePolicy"
              value="everyone"
              type="radio"
              class="h-4 w-4 rounded"
            />
            <span class="ml-3 text-gray-700">Everyone</span>
          </label>
          <label class="flex items-center">
            <input
              v-model="settings.messagePolicy"
              value="friends"
              type="radio"
              class="h-4 w-4 rounded"
            />
            <span class="ml-3 text-gray-700">Friends only</span>
          </label>
          <label class="flex items-center">
            <input
              v-model="settings.messagePolicy"
              value="nobody"
              type="radio"
              class="h-4 w-4 rounded"
            />
            <span class="ml-3 text-gray-700">Nobody</span>
          </label>
        </div>
      </div>

      <button
        @click="saveSettings"
        class="w-full px-6 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors"
      >
        Save Privacy Settings
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive } from 'vue'

const settings = reactive({
  showOnlineStatus: true,
  showLastSeen: true,
  readReceipts: true,
  typingIndicator: true,
  messagePolicy: 'everyone',
})

const saveSettings = () => {
  // TODO: Save settings to backend
  console.log('Saving privacy settings:', settings)
  alert('Privacy settings saved!')
}
</script>
