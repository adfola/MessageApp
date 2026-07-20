<template>
  <div class="max-w-2xl mx-auto p-4 sm:p-6 animate-fade-in text-gray-900 dark:text-gray-100">
    <h1 class="text-3xl font-bold mb-6 text-slate-800 dark:text-slate-105">Profile Settings</h1>

    <form @submit.prevent="handleSave" class="bg-white dark:bg-slate-900 border border-slate-200 dark:border-white/10 rounded-2xl p-6 space-y-6 shadow-xl">
      <!-- Avatar Upload Section -->
      <div>
        <label class="block text-sm font-semibold text-slate-600 dark:text-slate-300 mb-3">Profile Picture</label>
        <div class="flex items-center gap-6">
          <div class="relative group">
            <img
              :src="avatarPreview || defaultAvatar"
              class="w-24 h-24 rounded-full object-cover border-4 border-sky-500/20 shadow-md group-hover:opacity-85 transition-all"
            />
            <div v-if="avatarUploading" class="absolute inset-0 bg-black/50 rounded-full flex items-center justify-center">
              <div class="w-6 h-6 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
            </div>
          </div>
          <div class="flex flex-col gap-2">
            <label class="px-4 py-2 bg-sky-500 hover:bg-sky-600 text-white rounded-xl text-xs font-semibold cursor-pointer transition-all shadow-md">
              Upload Image
              <input type="file" accept="image/*" class="hidden" @change="handleAvatarUpload" />
            </label>
            <p class="text-xs text-slate-400">JPEG, PNG or WEBP. Max size 5MB.</p>
          </div>
        </div>
      </div>

      <!-- Username & Phone Number row -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label for="username" class="block text-sm font-medium text-slate-600 dark:text-slate-300 mb-2">Username</label>
          <input
            id="username"
            v-model="form.username"
            type="text"
            required
            class="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-500 text-gray-900 dark:text-slate-100 placeholder-slate-400"
          />
        </div>
        <div>
          <label for="phoneNumber" class="block text-sm font-medium text-slate-600 dark:text-slate-300 mb-2">Phone Number</label>
          <input
            id="phoneNumber"
            v-model="form.phoneNumber"
            type="tel"
            placeholder="+1 234 567 8900"
            class="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-500 text-gray-900 dark:text-slate-100 placeholder-slate-400"
          />
        </div>
      </div>

      <!-- First Name & Last Name row -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label for="firstName" class="block text-sm font-medium text-slate-600 dark:text-slate-300 mb-2">First Name</label>
          <input
            id="firstName"
            v-model="form.firstName"
            type="text"
            class="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-500 text-gray-900 dark:text-slate-100 placeholder-slate-400"
          />
        </div>
        <div>
          <label for="lastName" class="block text-sm font-medium text-slate-600 dark:text-slate-300 mb-2">Last Name</label>
          <input
            id="lastName"
            v-model="form.lastName"
            type="text"
            class="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-500 text-gray-900 dark:text-slate-100 placeholder-slate-400"
          />
        </div>
      </div>

      <!-- Status Selection -->
      <div>
        <label for="statusDropdown" class="block text-sm font-medium text-slate-600 dark:text-slate-300 mb-2">My Status</label>
        <div class="flex gap-3">
          <select
            id="statusDropdown"
            v-model="selectedStatusOption"
            @change="applyPresetStatus"
            class="px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-500 text-gray-900 dark:text-slate-100"
          >
            <option value="custom">Custom...</option>
            <option value="Available">Available</option>
            <option value="Busy">Busy</option>
            <option value="At School">At School</option>
            <option value="At Work">At Work</option>
            <option value="In a Meeting">In a Meeting</option>
            <option value="Sleeping">Sleeping</option>
            <option value="Hey there! I am using SecureChat.">Default</option>
          </select>
          <input
            v-model="form.statusText"
            type="text"
            placeholder="Set custom status info"
            class="flex-1 px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-500 text-gray-900 dark:text-slate-100 placeholder-slate-400"
          />
        </div>
      </div>

      <!-- Bio / About -->
      <div>
        <label for="bio" class="block text-sm font-medium text-slate-600 dark:text-slate-300 mb-2">About (Bio)</label>
        <textarea
          id="bio"
          v-model="form.bio"
          rows="3"
          placeholder="Tell friends about yourself..."
          class="w-full px-4 py-2.5 bg-slate-50 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-sky-500 text-gray-900 dark:text-slate-100 placeholder-slate-400"
        ></textarea>
      </div>

      <button
        type="submit"
        :disabled="isSaving"
        class="w-full px-6 py-3 bg-gradient-to-r from-sky-500 to-blue-600 text-white rounded-xl font-semibold hover:shadow-lg disabled:opacity-50 transition-all flex items-center justify-center gap-2"
      >
        <Icon v-if="isSaving" name="Loader" class="animate-spin" size="18" />
        {{ isSaving ? 'Saving Changes...' : 'Save Profile Changes' }}
      </button>
    </form>
  </div>
</template>

<script setup lang="ts">
import { reactive, onMounted, ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth.store'
import { usersApi } from '@/services/api/users'
import { useAlert } from '@/composables/useAlert'
import Icon from '@/components/ui/Icon.vue'

const authStore = useAuthStore()
const { showAlert } = useAlert()
const isSaving = ref(false)
const avatarUploading = ref(false)
const selectedStatusOption = ref('custom')

const form = reactive({
  username: '',
  firstName: '',
  lastName: '',
  phoneNumber: '',
  bio: '',
  statusText: '',
})

const defaultAvatar = computed(() => {
  const name = authStore.user?.display_name || authStore.user?.username || 'User'
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(name)}&background=random`
})

const avatarPreview = computed(() => {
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
  return ''
})

onMounted(() => {
  if (authStore.user) {
    form.username = authStore.user.username
    form.firstName = authStore.user.first_name || ''
    form.lastName = authStore.user.last_name || ''
    form.phoneNumber = authStore.user.phone_number || ''
    form.bio = authStore.user.bio || ''
    form.statusText = authStore.user.status_text || 'Hey there! I am using SecureChat.'
    
    // Set matching preset status option if it exists
    const presets = [
      'Available',
      'Busy',
      'At School',
      'At Work',
      'In a Meeting',
      'Sleeping',
      'Hey there! I am using SecureChat.'
    ]
    if (presets.includes(form.statusText)) {
      selectedStatusOption.value = form.statusText
    } else {
      selectedStatusOption.value = 'custom'
    }
  }
})

const applyPresetStatus = () => {
  if (selectedStatusOption.value !== 'custom') {
    form.statusText = selectedStatusOption.value
  }
}

const handleAvatarUpload = async (event: Event) => {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file || !authStore.user) return

  avatarUploading.value = true
  try {
    const updated = await usersApi.uploadAvatar(file)
    authStore.updateUser(updated)
    showAlert('Success', 'Profile picture updated successfully', 'success')
  } catch (err: any) {
    console.error('Failed to upload avatar:', err)
    showAlert('Upload Failed', err?.message || 'Could not upload profile picture', 'error')
  } finally {
    avatarUploading.value = false
  }
}

const handleSave = async () => {
  if (!authStore.user) return

  isSaving.value = true
  try {
    const updated = await usersApi.updateProfile({
      username: form.username,
      first_name: form.firstName || null,
      last_name: form.lastName || null,
      display_name: null,
      phone_number: form.phoneNumber || null,
      bio: form.bio || null,
      status_text: form.statusText || null,
    })
    authStore.updateUser(updated)
    showAlert('Success', 'Profile settings updated successfully', 'success')
  } catch (err: any) {
    console.error('Failed to save profile:', err)
    showAlert('Update Failed', err?.response?.data?.detail || err?.message || 'Could not update profile settings', 'error')
  } finally {
    isSaving.value = false
  }
}
</script>
