<template>
  <div class="pointer-events-none fixed right-4 top-4 z-50 flex w-[min(24rem,calc(100vw-2rem))] flex-col gap-2">
    <div
      v-for="alert in alerts"
      :key="alert.id"
      class="pointer-events-auto rounded-2xl border px-4 py-3 shadow-lg backdrop-blur"
      :class="alertClasses(alert.variant)"
    >
      <div class="flex items-start justify-between gap-3">
        <div>
          <p class="text-sm font-semibold">{{ alert.title }}</p>
          <p class="mt-1 text-sm opacity-90">{{ alert.message }}</p>
        </div>
        <button class="text-sm opacity-70 hover:opacity-100" @click="dismissAlert(alert.id)">×</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useAlert } from '@/composables/useAlert'

const { alerts, dismissAlert } = useAlert()

const alertClasses = (variant: 'success' | 'error' | 'info') => {
  switch (variant) {
    case 'success':
      return 'border-emerald-200 bg-emerald-50 text-emerald-900'
    case 'error':
      return 'border-rose-200 bg-rose-50 text-rose-900'
    default:
      return 'border-sky-200 bg-sky-50 text-sky-900'
  }
}
</script>
