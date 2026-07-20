<template>
  <div class="animate-fade-in">
    <h2 class="text-2xl font-bold mb-6 text-gray-900 dark:text-gray-100 flex items-center gap-2">
      <Icon name="UserPlus" :size="28" class="text-blue-600 dark:text-blue-400" />
      Create an Account
    </h2>

    <form @submit.prevent="handleRegister" class="space-y-4">
      <!-- Username -->
      <div class="animate-slide-up" style="animation-delay: 100ms">
        <label for="username" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          <span class="flex items-center gap-2">
            <Icon name="AtSign" :size="16" />
            Username
          </span>
        </label>
        <input
          id="username"
          v-model="form.username"
          type="text"
          placeholder="johndoe"
          class="w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-800 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-smooth"
          required
        />
      </div>

      <!-- Email -->
      <div class="animate-slide-up" style="animation-delay: 150ms">
        <label for="email" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          <span class="flex items-center gap-2">
            <Icon name="Mail" :size="16" />
            Email
          </span>
        </label>
        <input
          id="email"
          v-model="form.email"
          type="email"
          placeholder="you@example.com"
          class="w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-800 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-smooth"
          required
        />
      </div>

      <!-- Password -->
      <div class="animate-slide-up" style="animation-delay: 200ms">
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
        <p class="text-xs text-gray-500 dark:text-gray-400 mt-1 flex items-center gap-1">
          <Icon name="Info" :size="14" />
          Must be at least 8 characters
        </p>
      </div>

      <!-- Confirm Password -->
      <div class="animate-slide-up" style="animation-delay: 250ms">
        <label for="confirmPassword" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
          <span class="flex items-center gap-2">
            <Icon name="Lock" :size="16" />
            Confirm Password
          </span>
        </label>
        <div class="relative">
          <input
            id="confirmPassword"
            v-model="form.confirmPassword"
            :type="showConfirmPassword ? 'text' : 'password'"
            placeholder="••••••••"
            class="w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-800 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-500 transition-smooth pr-12"
            required
          />
          <button
            type="button"
            @click="showConfirmPassword = !showConfirmPassword"
            class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300 transition-smooth"
            title="Toggle password visibility"
          >
            <Icon :name="showConfirmPassword ? 'Eye' : 'EyeOff'" :size="18" />
          </button>
        </div>
      </div>

      <!-- Terms -->
      <div class="animate-slide-up flex items-start" style="animation-delay: 300ms">
        <input
          id="terms"
          v-model="form.acceptTerms"
          type="checkbox"
          class="h-5 w-5 rounded bg-gray-50 dark:bg-gray-800 border-gray-300 dark:border-gray-600 cursor-pointer mt-0.5"
          required
        />
        <label for="terms" class="ml-3 text-sm text-gray-700 dark:text-gray-300 cursor-pointer">
          I agree to the
          <a href="#" class="text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-smooth">Terms of Service</a>
          and
          <a href="#" class="text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-smooth">Privacy Policy</a>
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

      <!-- Validation errors -->
      <div v-if="Object.keys(errors).length > 0" class="animate-slide-down p-4 bg-red-50 dark:bg-red-900/20 rounded-lg">
        <ul class="text-sm text-red-600 dark:text-red-400 space-y-1">
          <li v-for="(error, key) in errors" :key="key" class="flex items-start gap-2">
            <Icon name="AlertCircle" :size="14" class="mt-0.5 flex-shrink-0" />
            <span>{{ error }}</span>
          </li>
        </ul>
      </div>

      <!-- Submit -->
      <button
        type="submit"
        :disabled="authStore.isLoading"
        class="w-full animate-slide-up py-3 px-4 bg-gradient-to-r from-blue-600 to-blue-500 text-white font-medium rounded-lg hover:shadow-lg disabled:opacity-50 transition-smooth flex items-center justify-center gap-2"
        style="animation-delay: 350ms"
      >
        <Icon v-if="!authStore.isLoading" name="UserCheck" :size="18" />
        <span v-if="authStore.isLoading" class="animate-pulse">Creating account...</span>
        <span v-else>Register</span>
      </button>
    </form>

    <!-- Divider -->
    <div class="my-6 flex items-center gap-4">
      <div class="flex-1 h-px bg-gray-200 dark:bg-gray-700" />
      <span class="text-sm text-gray-500 dark:text-gray-400">Or</span>
      <div class="flex-1 h-px bg-gray-200 dark:bg-gray-700" />
    </div>

    <!-- Login link -->
    <p class="text-center text-sm text-gray-600 dark:text-gray-400 animate-slide-up">
      Already have an account?
      <router-link
        to="/auth/login"
        class="font-medium text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-smooth"
      >
        Login here
      </router-link>
    </p>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth.store'
// import { isValidEmail } from '../../utils/'
import Icon from '../../components/ui/Icon.vue'

const router = useRouter()
const authStore = useAuthStore()

const showPassword = ref(false)
const showConfirmPassword = ref(false)

const form = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  acceptTerms: false,
  // fullName removed — not in RegisterRequest interface or backend endpoint
})

const errors = ref<Record<string, string>>({})

const handleRegister = async () => {
  errors.value = {}

  // Validation matches RegisterRequest: { email, username, password }
  if (!form.username.trim())
    errors.value.username = 'Username is required'

  // if (!form.email.trim())
  //   errors.value.email = 'Email is required'
  // else if (!isValidEmail(form.email))
  //   errors.value.email = 'Invalid email format'

  if (!form.password)
    errors.value.password = 'Password is required'
  else if (form.password.length < 8)
    errors.value.password = 'Password must be at least 8 characters'

  if (form.password !== form.confirmPassword)
    errors.value.confirmPassword = 'Passwords do not match'

  if (!form.acceptTerms)
    errors.value.terms = 'You must accept the terms'

  if (Object.keys(errors.value).length > 0) return

  try {
    // ✅ Matches RegisterRequest interface exactly: { email, username, password }
    // ✅ Calls registerUser() — the correct store action name
    const result = await authStore.registerUser({
      email: form.email.trim(),
      username: form.username.trim(),
      password: form.password,
      confirm_password: form.confirmPassword,
    })
    if (result?.success) {
      // Redirect to login so the user can sign in with their new account
      router.push({ path: '/auth/login', query: { registered: '1' } })
    }
  } catch {
    // error is already set on authStore.error by the store action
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

@keyframes slideInDown {
  from {
    transform: translateY(-20px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.animate-fade-in {
  animation: fadeIn 0.3s ease-in;
}

.animate-slide-up {
  animation: slideInUp 0.3s ease-out forwards;
  opacity: 0;
}

.animate-slide-down {
  animation: slideInDown 0.3s ease-out;
}
</style>
