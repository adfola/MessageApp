<template>
  <Transition name="fade">
    <div
      v-if="alertState.show"
      class="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/60 p-4 backdrop-blur-sm"
      @click.self="dismiss(false)"
    >
      <div
        class="w-full max-w-sm overflow-hidden rounded-3xl border border-white/10 bg-slate-900/90 p-6 text-slate-100 shadow-2xl transition-all duration-300 animate-scale-in"
      >
        <!-- Header / Title -->
        <h3 class="text-lg font-bold text-white mb-2">{{ alertState.title }}</h3>
        
        <!-- Body / Message -->
        <p class="text-sm text-slate-300 mb-6 leading-relaxed">{{ alertState.message }}</p>

        <!-- Actions -->
        <div class="flex justify-end gap-3">
          <button
            v-if="alertState.isConfirm"
            @click="dismiss(false)"
            class="px-4 py-2 bg-transparent text-slate-300 hover:text-white font-medium text-sm rounded-xl transition-all hover:bg-white/5"
          >
            Cancel
          </button>
          <button
            @click="dismiss(true)"
            class="px-5 py-2 bg-gradient-to-r from-sky-500 to-blue-600 text-white font-semibold text-sm rounded-xl hover:shadow-lg hover:shadow-sky-500/20 hover:scale-[1.02] active:scale-[0.98] transition-all"
          >
            Confirm
          </button>
        </div>
      </div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { useCustomAlert } from '@/composables/useCustomAlert'

const { alertState, handleAction } = useCustomAlert()

const dismiss = (status: boolean) => {
  handleAction(status)
}
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@keyframes scaleIn {
  from {
    transform: scale(0.95);
    opacity: 0;
  }
  to {
    transform: scale(1);
    opacity: 1;
  }
}

.animate-scale-in {
  animation: scaleIn 0.25s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
</style>
