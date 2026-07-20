<template>
  <div class="min-h-screen bg-gradient-to-b from-blue-50 to-white">
    <!-- Navbar -->
    <nav class="sticky top-0 z-50 backdrop-blur-xl bg-white/80 border-b border-blue-100">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <!-- Logo -->
          <div class="flex items-center gap-2">
            <div class="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-400 to-blue-600 flex items-center justify-center text-white font-bold">
              SC
            </div>
            <span class="font-bold text-lg text-gray-900">SecureChat</span>
          </div>

          <!-- Navigation Links -->
          <div class="hidden md:flex items-center gap-8">
            <router-link to="/" class="text-gray-700 hover:text-blue-600 font-medium transition">
              Home
            </router-link>
            <router-link to="/features" class="text-gray-700 hover:text-blue-600 font-medium transition">
              Features
            </router-link>
            <router-link to="/about" class="text-gray-700 hover:text-blue-600 font-medium transition">
              About
            </router-link>
          </div>

          <!-- Auth Buttons -->
          <div class="flex items-center gap-4">
            <router-link
              to="/auth/login"
              class="px-4 py-2 text-blue-600 hover:text-blue-700 font-medium transition"
            >
              Sign In
            </router-link>
            <router-link
              to="/auth/register"
              class="px-6 py-2 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-lg hover:shadow-lg transition transform hover:scale-105"
            >
              Sign Up
            </router-link>
          </div>
        </div>
      </div>
    </nav>

    <!-- Content -->
    <router-view />
  </div>
</template>

<script setup lang="ts">
// Public layout component
</script>
