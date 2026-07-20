<template>
  <div>
    <h2 class="text-2xl font-bold mb-2">Verify Your Email</h2>
    <p class="text-gray-600 mb-6">Verifying your email address...</p>

    <div v-if="loading" class="text-center">
      <div class="inline-block">
        <div class="w-12 h-12 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin" />
      </div>
      <p class="mt-4 text-gray-600">Please wait...</p>
    </div>

    <div v-else>
      <div v-if="success" class="p-6 bg-green-50 border border-green-200 rounded-lg text-center">
        <svg class="w-16 h-16 text-green-600 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <h3 class="text-lg font-medium text-green-900 mb-2">Email Verified!</h3>
        <p class="text-green-700 mb-4">Your email has been successfully verified.</p>
        <router-link
          to="/dashboard"
          class="inline-block px-6 py-2 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition-colors"
        >
          Go to Dashboard
        </router-link>
      </div>

      <div v-else class="p-6 bg-red-50 border border-red-200 rounded-lg text-center">
        <svg class="w-16 h-16 text-red-600 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4v.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <h3 class="text-lg font-medium text-red-900 mb-2">Verification Failed</h3>
        <p class="text-red-700 mb-4">{{ error }}</p>
        <router-link
          to="/auth/login"
          class="inline-block px-6 py-2 bg-red-600 text-white rounded-lg font-medium hover:bg-red-700 transition-colors"
        >
          Back to Login
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { authApi } from '@/services/api/auth'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const success = ref(false)
const error = ref('')

onMounted(async () => {
  try {
    const token = route.params.token as string
    await authApi.verifyEmail(token)
    success.value = true
    setTimeout(() => {
      router.push('/dashboard')
    }, 2000)
  } catch (err) {
    success.value = false
    error.value = err instanceof Error ? err.message : 'Failed to verify email'
  } finally {
    loading.value = false
  }
})
</script>
