<template>
  <div class="p-6 animate-fade-in">
    <div class="max-w-2xl mx-auto">
      <!-- Header -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-gray-900 dark:text-gray-100 mb-2 flex items-center gap-2">
          <Icon name="Shield" size="32" class="text-blue-600 dark:text-blue-400" />
          Security Settings
        </h1>
        <p class="text-gray-600 dark:text-gray-400">Manage your account security and password</p>
      </div>

      <div class="space-y-6">
        <!-- Change Password -->
        <div class="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg border border-gray-200 dark:border-gray-700 animate-slide-up">
          <div class="flex items-center gap-3 mb-6">
            <Icon name="Lock" size="24" class="text-blue-600 dark:text-blue-400" />
            <h2 class="text-xl font-bold text-gray-900 dark:text-gray-100">Change Password</h2>
          </div>

          <form @submit.prevent="handleChangePassword" class="space-y-4">
            <!-- Current Password -->
            <div>
              <label for="currentPassword" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Current Password
              </label>
              <div class="relative">
                <input
                  id="currentPassword"
                  v-model="passwordForm.currentPassword"
                  :type="showCurrentPassword ? 'text' : 'password'"
                  class="w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-gray-100 placeholder-gray-500 dark:placeholder-gray-400 transition-smooth pr-12"
                  required
                />
                <button
                  type="button"
                  @click="showCurrentPassword = !showCurrentPassword"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300 transition-smooth"
                  title="Toggle password visibility"
                >
                  <Icon :name="showCurrentPassword ? 'Eye' : 'EyeOff'" size="18" />
                </button>
              </div>
            </div>

            <!-- New Password -->
            <div>
              <label for="newPassword" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                New Password
              </label>
              <div class="relative">
                <input
                  id="newPassword"
                  v-model="passwordForm.newPassword"
                  :type="showNewPassword ? 'text' : 'password'"
                  class="w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-gray-100 placeholder-gray-500 dark:placeholder-gray-400 transition-smooth pr-12"
                  required
                />
                <button
                  type="button"
                  @click="showNewPassword = !showNewPassword"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300 transition-smooth"
                  title="Toggle password visibility"
                >
                  <Icon :name="showNewPassword ? 'Eye' : 'EyeOff'" size="18" />
                </button>
              </div>
              <p class="text-xs text-gray-500 dark:text-gray-400 mt-1">Must be at least 8 characters</p>
            </div>

            <!-- Confirm Password -->
            <div>
              <label for="confirmPassword" class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Confirm New Password
              </label>
              <div class="relative">
                <input
                  id="confirmPassword"
                  v-model="passwordForm.confirmPassword"
                  :type="showConfirmPassword ? 'text' : 'password'"
                  class="w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 bg-gray-50 dark:bg-gray-700 text-gray-900 dark:text-gray-100 placeholder-gray-500 dark:placeholder-gray-400 transition-smooth pr-12"
                  required
                />
                <button
                  type="button"
                  @click="showConfirmPassword = !showConfirmPassword"
                  class="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300 transition-smooth"
                  title="Toggle password visibility"
                >
                  <Icon :name="showConfirmPassword ? 'Eye' : 'EyeOff'" size="18" />
                </button>
              </div>
            </div>

            <!-- Messages -->
            <div v-if="successMsg" class="p-3 bg-green-50 dark:bg-green-900/20 rounded-lg flex items-start gap-2">
              <Icon name="CheckCircle" size="18" class="text-green-600 dark:text-green-400 flex-shrink-0 mt-0.5" />
              <p class="text-sm text-green-600 dark:text-green-400">{{ successMsg }}</p>
            </div>
            
            <div v-if="passwordError" class="p-3 bg-red-50 dark:bg-red-900/20 rounded-lg flex items-start gap-2">
              <Icon name="AlertCircle" size="18" class="text-red-600 dark:text-red-400 flex-shrink-0 mt-0.5" />
              <p class="text-sm text-red-600 dark:text-red-400">{{ passwordError }}</p>
            </div>

            <button
              type="submit"
              :disabled="isLoading"
              class="w-full px-6 py-3 bg-gradient-to-r from-blue-600 to-blue-500 text-white rounded-lg font-medium hover:shadow-lg transition-smooth flex items-center justify-center gap-2 disabled:opacity-50"
            >
              <Icon name="Save" size="18" />
              {{ isLoading ? 'Updating...' : 'Update Password' }}
            </button>
          </form>
        </div>

        <!-- Active Sessions -->
        <div class="bg-white dark:bg-gray-800 rounded-2xl p-6 shadow-lg border border-gray-200 dark:border-gray-700 animate-slide-up" style="animation-delay: 100ms">
          <div class="flex items-center gap-3 mb-6">
            <Icon name="Activity" size="24" class="text-blue-600 dark:text-blue-400" />
            <h2 class="text-xl font-bold text-gray-900 dark:text-gray-100">Active Sessions</h2>
          </div>

          <div class="space-y-3">
            <div class="p-4 bg-gray-50 dark:bg-gray-700/50 rounded-xl flex items-center justify-between border border-gray-200 dark:border-gray-600">
              <div class="flex items-center gap-3">
                <Icon name="Monitor" size="20" class="text-gray-600 dark:text-gray-400" />
                <div>
                  <p class="font-medium text-gray-900 dark:text-gray-100">Current Session</p>
                  <p class="text-sm text-gray-600 dark:text-gray-400">{{ getCurrentLocation() }}</p>
                </div>
              </div>
              <span class="inline-flex items-center gap-1 px-3 py-1 bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400 rounded-full text-xs font-medium">
                <span class="w-2 h-2 bg-green-500 rounded-full" />
                Active
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth.store'
import Icon from '@/components/ui/Icon.vue'

const authStore = useAuthStore()

const showCurrentPassword = ref(false)
const showNewPassword = ref(false)
const showConfirmPassword = ref(false)
const passwordError = ref('')
const successMsg = ref('')

const isLoading = computed(() => authStore.isLoading)

const passwordForm = reactive({
  currentPassword: '',
  newPassword: '',
  confirmPassword: '',
})

const handleChangePassword = async () => {
  passwordError.value = ''
  successMsg.value = ''

  if (!passwordForm.currentPassword) {
    passwordError.value = 'Current password is required'
    return
  }
  if (!passwordForm.newPassword) {
    passwordError.value = 'New password is required'
    return
  }
  if (passwordForm.newPassword.length < 8) {
    passwordError.value = 'Password must be at least 8 characters'
    return
  }
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    passwordError.value = 'Passwords do not match'
    return
  }

  try {
    await authStore.changePassword({
      current_password: passwordForm.currentPassword,
      new_password: passwordForm.newPassword,
    })
    successMsg.value = 'Password updated successfully'
    passwordForm.currentPassword = ''
    passwordForm.newPassword = ''
    passwordForm.confirmPassword = ''
  } catch (err: any) {
    passwordError.value = err.message || 'Failed to change password'
  }
}

const getCurrentLocation = (): string => {
  try {
    const userAgent = navigator.userAgent
    if (userAgent.includes('Windows')) return 'Windows · Browser'
    if (userAgent.includes('Mac')) return 'macOS · Safari'
    if (userAgent.includes('Linux')) return 'Linux · Firefox'
    return 'Unknown Device'
  } catch {
    return 'Unknown Device'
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

.animate-fade-in {
  animation: fadeIn 0.3s ease-in;
}

.animate-slide-up {
  animation: slideInUp 0.3s ease-out forwards;
  opacity: 0;
}
</style>
