<template>
  <div>
    <h2 class="text-2xl font-bold mb-2">Reset Your Password</h2>
    <p class="text-gray-600 mb-6">Enter a new password for your account</p>

    <form @submit.prevent="handleReset" class="space-y-4">
      <div>
        <label for="password" class="block text-sm font-medium text-gray-700 mb-2">New Password</label>
        <input
          id="password"
          v-model="form.password"
          type="password"
          placeholder="••••••••"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white/50"
          required
        />
      </div>

      <div>
        <label for="confirmPassword" class="block text-sm font-medium text-gray-700 mb-2">
          Confirm Password
        </label>
        <input
          id="confirmPassword"
          v-model="form.confirmPassword"
          type="password"
          placeholder="••••••••"
          class="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white/50"
          required
        />
      </div>

      <div v-if="error" class="p-4 bg-red-50 border border-red-200 rounded-lg">
        <p class="text-sm text-red-600">{{ error }}</p>
      </div>

      <button
        type="submit"
        :disabled="isLoading"
        class="w-full py-2 px-4 bg-gradient-to-r from-blue-600 to-blue-500 text-white font-medium rounded-lg hover:shadow-lg disabled:opacity-50 transition-all duration-200"
      >
        {{ isLoading ? 'Resetting...' : 'Reset Password' }}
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
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { authApi } from '@/services/api/auth'

const route = useRoute()
const router = useRouter()

const form = reactive({
  password: '',
  confirmPassword: '',
})

const isLoading = ref(false)
const error = ref('')

const handleReset = async () => {
  error.value = ''

  if (!form.password || !form.confirmPassword) {
    error.value = 'Please fill in all fields'
    return
  }

  if (form.password !== form.confirmPassword) {
    error.value = 'Passwords do not match'
    return
  }

  isLoading.value = true
  try {
    const token = route.params.token as string
    await authApi.resetPassword(token, form.password)
    router.push('/auth/login')
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Failed to reset password'
  } finally {
    isLoading.value = false
  }
}
</script>
