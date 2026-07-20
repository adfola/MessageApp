<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 via-white to-blue-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 flex items-center justify-center p-4 relative overflow-hidden">
    <!-- Glassmorphism decoration -->
    <div class="absolute inset-0 overflow-hidden pointer-events-none">
      <div class="absolute top-0 right-0 w-96 h-96 bg-blue-200 dark:bg-blue-900/40 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob" />
      <div class="absolute bottom-0 left-0 w-96 h-96 bg-blue-300 dark:bg-blue-800/40 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob" style="animation-delay: 2s" />
      <div class="absolute top-1/2 left-1/2 w-96 h-96 bg-purple-300 dark:bg-purple-800/40 rounded-full mix-blend-multiply filter blur-3xl opacity-20 animate-blob" style="animation-delay: 4s" />
    </div>

    <!-- Content -->
    <div class="relative z-10 w-full max-w-md">
      <div class="backdrop-blur-xl bg-white/40 dark:bg-gray-800/40 rounded-3xl shadow-2xl p-8 hover:shadow-3xl transition-smooth border border-white/20 dark:border-gray-700/30 animate-fade-in">
        <!-- Header -->
        <div class="text-center mb-8">
          <div class="flex justify-center mb-4">
            <div class="w-16 h-16 bg-gradient-to-r from-blue-600 to-blue-400 dark:from-blue-500 dark:to-blue-700 rounded-2xl flex items-center justify-center shadow-lg">
              <Icon name="MessageSquare" size="32" class="text-white" />
            </div>
          </div>
          <h1 class="text-4xl font-bold bg-gradient-to-r from-blue-600 to-blue-400 dark:from-blue-400 dark:to-blue-600 bg-clip-text text-transparent mb-2">
            SecureChat
          </h1>
          <p class="text-gray-600 dark:text-gray-400 font-medium">Secure, Private, Connected</p>
        </div>

        <!-- Route content -->
        <router-view />
      </div>

      <!-- Footer link -->
      <div class="text-center mt-8 text-sm text-gray-600 dark:text-gray-400 animate-slide-up">
        <p>Made with <Icon name="Heart" size="16" class="text-red-500 inline" /> for secure communications</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import Icon from '@/components/ui/Icon.vue'
</script>

<style scoped>
@keyframes blob {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  33% {
    transform: translate(30px, -50px) scale(1.1);
  }
  66% {
    transform: translate(-20px, 20px) scale(0.9);
  }
}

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

.animate-blob {
  animation: blob 7s infinite;
}

.animate-fade-in {
  animation: fadeIn 0.5s ease-in;
}

.animate-slide-up {
  animation: slideInUp 0.5s ease-out 0.3s backwards;
}
</style>
