<template>
  <div class="animate-fade-in">
    <h2 class="text-2xl font-bold mb-6 text-gray-900 dark:text-gray-100">Login to SecureChat</h2>

    <!-- Registration success banner -->
    <div
      v-if="justRegistered"
      class="mb-4 p-4 bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg flex items-start gap-3 animate-slide-down"
    >
      <Icon name="CheckCircle" :size="20" class="text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
      <div>
        <p class="text-sm font-medium text-green-700 dark:text-green-300">Account created successfully! 🎉</p>
        <p class="text-xs text-green-600 dark:text-green-400 mt-0.5">Please log in with your new credentials below.</p>
      </div>
    </div>

    <form @submit.prevent="handleLogin" class="space-y-4">
      <!-- username -->
      <div class="animate-slide-up" style="animation-delay: 50ms">
        <label for="username" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          <span class="flex items-center gap-2">
            <Icon name="User" :size="16" />
            Username
          </span>
        </label>
        <input
          id="username"
          v-model="form.username"
          type="text"
          placeholder="Enter your username"
          class="w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-800 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-smooth"
          required
        />
        <p v-if="errors.username" class="text-red-500 text-sm mt-1 flex items-center gap-1">
          <Icon name="AlertCircle" :size="14" />
          {{ errors.username }}
        </p>
      </div>

      <!-- Password -->
      <div class="animate-slide-up" style="animation-delay: 100ms">
        <label for="password" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          <span class="flex items-center gap-2">
            <Icon name="Lock" :size="16" />
            Password
          </span>
        </label>
        <div class="relative">
          <input
            id="password"
            v-model="form.password"
            :type="showPassword ? 'text' : 'password'"
            placeholder="••••••••"
            class="w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-800 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-smooth pr-12"
            required
          />
          <button
            type="button"
            @click="showPassword = !showPassword"
            class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300 transition-smooth"
            title="Toggle password visibility"
          >
            <Icon :name="showPassword ? 'Eye' : 'EyeOff'" :size="18" />
          </button>
        </div>
      </div>

      <!-- Remember me -->
      <div class="animate-slide-up flex items-center" style="animation-delay: 150ms">
        <input
          id="remember"
          v-model="form.rememberMe"
          type="checkbox"
          class="h-4 w-4 rounded bg-gray-50 dark:bg-gray-800 border-gray-300 dark:border-gray-600 cursor-pointer"
        />
        <label for="remember" class="ml-2 text-sm text-gray-700 dark:text-gray-300 cursor-pointer">
          Remember me
        </label>
      </div>

      <!-- Error message -->
      <div
        v-if="authStore.error"
        class="animate-slide-down p-4 bg-red-50 dark:bg-red-900/20 rounded-lg flex items-start gap-3"
      >
        <Icon name="AlertCircle" :size="20" class="text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
        <p class="text-sm text-red-600 dark:text-red-400">{{ authStore.error }}</p>
      </div>

      <!-- Submit -->
      <button
        type="submit"
        :disabled="authStore.isLoading"
        class="w-full animate-slide-up py-3 px-4 bg-gradient-to-r from-blue-600 to-blue-500 text-white font-medium rounded-lg hover:shadow-lg disabled:opacity-50 transition-smooth flex items-center justify-center gap-2"
        style="animation-delay: 200ms"
      >
        <Icon v-if="!authStore.isLoading" name="LogIn" :size="18" />
        <span v-if="authStore.isLoading" class="animate-pulse">Logging in...</span>
        <span v-else>Login</span>
      </button>
    </form>

    <!-- Divider -->
    <div class="my-6 flex items-center gap-4">
      <div class="flex-1 h-px bg-gray-200 dark:bg-gray-700" />
      <span class="text-sm text-gray-500 dark:text-gray-400">Or</span>
      <div class="flex-1 h-px bg-gray-200 dark:bg-gray-700" />
    </div>

    <!-- Register link -->
    <p class="text-center text-sm text-gray-600 dark:text-gray-400 animate-slide-up">
      Don't have an account?
      <router-link
        to="/auth/register"
        class="font-medium text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-smooth"
      >
        Register here
      </router-link>
    </p>

    <!-- Forgot password -->
    <p class="text-center text-sm text-gray-600 dark:text-gray-400 mt-3 animate-slide-up">
      <router-link
        to="/auth/forgot-password"
        class="font-medium text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-smooth"
      >
        Forgot password?
      </router-link>
    </p>
  </div>
</template>


<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth.store'
import Icon from '../../components/ui/Icon.vue'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const showPassword = ref(false)

// Show a green banner if the user just registered
const justRegistered = computed(() => route.query.registered === '1')

const form = reactive({
  username: '',   // ← sent directly to backend as `username`
  password: '',
  rememberMe: false,
})

const errors = ref<Record<string, string>>({})

const handleLogin = async () => {
  errors.value = {}

  if (!form.username.trim()) {
    errors.value.username = 'Username is required'
    return
  }
  if (!form.password) {
    errors.value.password = 'Password is required'
    return
  }

  try {
    await authStore.loginUser({
      username: form.username.trim(),
      password: form.password,
    })
    router.push('/dashboard')
  } catch {
    // error is already set on authStore.error by the store action
  }
}
</script>
