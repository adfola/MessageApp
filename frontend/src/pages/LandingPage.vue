<template>
  <div class="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans overflow-x-hidden">
    <!-- Navbar -->
    <nav class="max-w-7xl mx-auto w-full px-6 py-6 flex justify-between items-center z-10">
      <div class="flex items-center gap-3">
        <div class="h-10 w-10 flex items-center justify-center rounded-2xl bg-gradient-to-br from-sky-400 to-blue-600 shadow-lg shadow-sky-500/20">
          <Icon name="MessageSquare" size="22" class="text-white" />
        </div>
        <span class="text-xl font-bold tracking-tight text-white bg-clip-text bg-gradient-to-r from-white to-slate-300">
          SecureChat
        </span>
      </div>
      <div class="flex gap-4">
        <router-link to="/auth/login" class="px-5 py-2 text-slate-300 hover:text-white text-sm font-medium transition-all">
          Sign In
        </router-link>
        <router-link to="/auth/register" class="px-5 py-2 bg-white/10 hover:bg-white/20 text-white rounded-xl text-sm font-medium transition-all border border-white/10">
          Create Account
        </router-link>
      </div>
    </nav>

    <!-- Hero Section -->
    <section class="max-w-7xl mx-auto px-6 py-16 md:py-28 flex-1 grid md:grid-cols-2 gap-16 items-center w-full">
      <!-- Left: Catchy text with slide-in animation -->
      <div class="space-y-8 animate-slide-left">
        <div class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-sky-500/10 border border-sky-500/20 text-sky-400 text-xs font-semibold">
          <span class="w-1.5 h-1.5 rounded-full bg-sky-400 animate-ping"></span>
          Fast & Protected Instant Messaging
        </div>

        <h1 class="text-5xl md:text-6xl lg:text-7xl font-extrabold tracking-tight text-white leading-[1.1]">
          Seamless <br/>
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-sky-400 to-blue-500">
            Real-Time
          </span> <br/>
          Conversations.
        </h1>

        <p class="text-lg md:text-xl text-slate-400 leading-relaxed max-w-lg">
          Experience ultra-fast, encrypted messaging with zero lag. Connect instantly with your friends through a beautiful, clean interface.
        </p>

        <div class="flex flex-col sm:flex-row gap-4 pt-2">
          <router-link
            to="/auth/register"
            class="px-8 py-4 bg-gradient-to-r from-sky-500 to-blue-600 text-white rounded-2xl font-bold shadow-xl shadow-sky-500/20 hover:shadow-sky-500/35 hover:scale-[1.03] transition-all text-center text-base"
          >
            Get Started Now
          </router-link>
          <router-link
            to="/auth/login"
            class="px-8 py-4 bg-slate-900 hover:bg-slate-800 text-slate-200 hover:text-white rounded-2xl font-bold border border-white/10 transition-all text-center text-base"
          >
            Open Web App
          </router-link>
        </div>
      </div>

      <!-- Right: Sliding chat simulation of communication between two parties -->
      <div class="relative w-full max-w-md mx-auto md:max-w-none animate-slide-right">
        <div class="absolute inset-0 bg-gradient-to-br from-sky-500/10 to-blue-600/10 rounded-[2.5rem] blur-3xl opacity-60"></div>
        <div class="relative bg-slate-900/90 border border-white/10 rounded-[2rem] p-6 shadow-2xl backdrop-blur-md">
          <!-- Chat Header mockup -->
          <div class="flex items-center justify-between pb-4 border-b border-white/10 mb-4">
            <div class="flex items-center gap-3">
              <div class="relative">
                <div class="w-10 h-10 rounded-full bg-gradient-to-tr from-sky-400 to-blue-500 flex items-center justify-center font-bold text-white shadow-md">
                  SC
                </div>
                <span class="absolute bottom-0 right-0 w-2.5 h-2.5 bg-emerald-500 rounded-full border-2 border-slate-900"></span>
              </div>
              <div>
                <h3 class="font-bold text-sm text-white">Live Conversation</h3>
                <p class="text-[11px] text-emerald-400">Active chat session</p>
              </div>
            </div>
            <div class="flex gap-2">
              <span class="w-2.5 h-2.5 rounded-full bg-slate-700"></span>
              <span class="w-2.5 h-2.5 rounded-full bg-slate-700"></span>
            </div>
          </div>

          <!-- Animated Chat bubble stream -->
          <div class="space-y-4 min-h-[300px] flex flex-col justify-end">
            <!-- Bubble 1: Left Party (Sarah) -->
            <div class="flex gap-2 items-end animate-bubble-1 opacity-0">
              <div class="w-8 h-8 rounded-full bg-sky-500/20 border border-sky-400/30 flex items-center justify-center text-xs font-bold text-sky-300">
                SR
              </div>
              <div class="bg-slate-800 text-slate-100 rounded-2xl rounded-bl-sm px-4 py-2.5 text-sm max-w-[80%] shadow-md">
                <p class="text-[11px] font-semibold text-sky-400 mb-0.5">Sarah</p>
                <p>Hey John! Have you tried the new SecureChat app yet? ⚡</p>
              </div>
            </div>

            <!-- Bubble 2: Right Party (John) -->
            <div class="flex gap-2 items-end justify-end animate-bubble-2 opacity-0">
              <div class="bg-gradient-to-br from-sky-500 to-blue-600 text-white rounded-2xl rounded-br-sm px-4 py-2.5 text-sm max-w-[80%] shadow-md text-right">
                <p class="text-[11px] font-semibold text-sky-200 mb-0.5">John</p>
                <p>Yes! It feels incredibly fast and smooth. Emojis work instantly! 🎉</p>
              </div>
              <div class="w-8 h-8 rounded-full bg-blue-500/20 border border-blue-400/30 flex items-center justify-center text-xs font-bold text-blue-300">
                JN
              </div>
            </div>

            <!-- Bubble 3: Left Party (Sarah) -->
            <div class="flex gap-2 items-end animate-bubble-3 opacity-0">
              <div class="w-8 h-8 rounded-full bg-sky-500/20 border border-sky-400/30 flex items-center justify-center text-xs font-bold text-sky-300">
                SR
              </div>
              <div class="bg-slate-800 text-slate-100 rounded-2xl rounded-bl-sm px-4 py-2.5 text-sm max-w-[80%] shadow-md">
                <p class="text-[11px] font-semibold text-sky-400 mb-0.5">Sarah</p>
                <p>Absolutely, messages deliver in milliseconds. Loving the layout! 😍</p>
              </div>
            </div>

            <!-- Typing dot indicators -->
            <div class="flex items-center gap-1.5 px-3 py-2 bg-slate-800/40 rounded-xl w-16 justify-center animate-pulse">
              <span class="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce [animation-delay:-0.3s]"></span>
              <span class="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce [animation-delay:-0.15s]"></span>
              <span class="w-1.5 h-1.5 bg-slate-500 rounded-full animate-bounce"></span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="border-t border-white/5 py-8 text-center text-sm text-slate-600 bg-slate-950/80">
      <p>&copy; 2026 SecureChat. Fast, encrypted, simple.</p>
    </footer>
  </div>
</template>

<script setup lang="ts">
import Icon from '@/components/ui/Icon.vue'
</script>

<style scoped>
/* Custom animations for premium landing page */
.animate-slide-left {
  animation: slideLeft 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

.animate-slide-right {
  animation: slideRight 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes slideLeft {
  from { opacity: 0; transform: translateX(-50px); }
  to { opacity: 1; transform: translateX(0); }
}

@keyframes slideRight {
  from { opacity: 0; transform: translateX(50px); }
  to { opacity: 1; transform: translateX(0); }
}

/* Chat bubble sequence animations */
.animate-bubble-1 {
  animation: bubbleFadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) 0.5s forwards;
}

.animate-bubble-2 {
  animation: bubbleFadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) 2s forwards;
}

.animate-bubble-3 {
  animation: bubbleFadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) 3.5s forwards;
}

@keyframes bubbleFadeIn {
  from { opacity: 0; transform: translateY(15px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
