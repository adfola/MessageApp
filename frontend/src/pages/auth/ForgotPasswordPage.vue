<template>
  <div>
    <h2 class="text-2xl font-bold mb-2">Forgot Your Password?</h2>
    <p class="text-gray-600 mb-6">Enter your email to receive a password reset link</p>

    <form @submit.prevent="handleSubmit" class="space-y-4">
      <div>
        <label for="email" class="block text-sm font-medium text-gray-700 mb-2">Email</label>
        <input
          id="email"
          v-model="email"
          type="email"
          placeholder="you@example.com"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white/50"
          required
        />
      </div>

      <div v-if="message" :class="[
        'p-4 rounded-lg',
        isSuccess ? 'bg-green-50 border border-green-200' : 'bg-red-50 border border-red-200'
      ]">
        <p :class="isSuccess ? 'text-green-600' : 'text-red-600'" class="text-sm">
          {{ message }}
        </p>
      </div>

      <button
        type="submit"
        :disabled="isLoading"
        class="w-full py-2 px-4 bg-gradient-to-r from-blue-600 to-blue-500 text-white font-medium rounded-lg hover:shadow-lg disabled:opacity-50 transition-all duration-200"
      >
        {{ isLoading ? 'Sending...' : 'Send Reset Link' }}
      </button>
    </form>

    <p class="text-center text-sm text-gray-600 mt-6">
      <router-link to="/auth/login" class="font-medium text-blue-600 hover:text-blue-700">
        Back to login
      </router-link>
    </p>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { authApi } from "../../services/api/auth"

const email = ref('')
const isLoading = ref(false)
const message = ref('')
const isSuccess = ref(false)

const handleSubmit = async () => {
  message.value = ''
  isLoading.value = true

  try {
    await authApi.forgotPassword(email.value)
    message.value = 'Check your email for a password reset link'
    isSuccess.value = true
    email.value = ''
  } catch (err) {
    message.value = err instanceof Error ? err.message : 'Failed to send reset email'
    isSuccess.value = false
  } finally {
    isLoading.value = false
  }
}
</script>
