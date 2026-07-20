import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from "../../stores/auth.store"

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    component: () => import('@/app/layouts/PublicLayout.vue'),
    children: [
      {
        path: '',
        name: 'Home',
        component: () => import('@/pages/LandingPage.vue'),
      },
      {
        path: 'features',
        name: 'Features',
        component: () => import('@/pages/LandingPage.vue'),
      },
      {
        path: 'about',
        name: 'About',
        component: () => import('@/pages/LandingPage.vue'),
      },
    ],
  },
  {
    path: '/auth',
    component: () => import('@/app/layouts/AuthLayout.vue'),
    children: [
      {
        path: 'login',
        name: 'Login',
        component: () => import('@/pages/auth/LoginPage.vue'),
      },
      {
        path: 'register',
        name: 'Register',
        component: () => import('@/pages/auth/RegisterPage.vue'),
      },
      {
        path: 'forgot-password',
        name: 'ForgotPassword',
        component: () => import('@/pages/auth/ForgotPasswordPage.vue'),
      },
      {
        path: 'reset-password/:token',
        name: 'ResetPassword',
        component: () => import('@/pages/auth/ResetPasswordPage.vue'),
      },
      {
        path: 'verify-email/:token',
        name: 'VerifyEmail',
        component: () => import('@/pages/auth/VerifyEmailPage.vue'),
      },
    ],
  },
  {
    path: '/dashboard',
    component: () => import('@/app/layouts/DashboardLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'ChatDashboard',
        component: () => import('@/pages/chat/ChatDashboard.vue'),
      },
      {
        path: 'search',
        name: 'SearchUsers',
        component: () => import('@/pages/search/SearchUsersPage.vue'),
      },
      {
        path: 'friends',
        name: 'Friends',
        component: () => import('@/pages/profile/FriendsPage.vue'),
      },
      {
        path: 'notifications',
        name: 'Notifications',
        component: () => import('@/pages/chat/NotificationsPage.vue'),
      },
      {
        path: 'friend-requests',
        name: 'FriendRequests',
        component: () => import('@/pages/profile/FriendRequestsPage.vue'),
      },
    ],
  },
  {
    path: '/settings',
    component: () => import('@/app/layouts/SettingsLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Settings',
        component: () => import('@/pages/settings/SettingsPage.vue'),
      },
      {
        path: 'profile',
        name: 'ProfileSettings',
        component: () => import('@/pages/settings/ProfileSettings.vue'),
      },
      {
        path: 'security',
        name: 'SecuritySettings',
        component: () => import('@/pages/settings/SecuritySettings.vue'),
      },
      {
        path: 'privacy',
        name: 'PrivacySettings',
        component: () => import('@/pages/settings/PrivacySettings.vue'),
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/pages/NotFoundPage.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// Navigation guard - only enforce auth on protected routes
router.beforeEach((to, _from, next) => {
  const authStore = useAuthStore()
  const requiresAuth = to.matched.some((record) => record.meta.requiresAuth)

  if (requiresAuth && !authStore.isAuthenticated) {
    // Only redirect to login for protected routes
    next({
      path: '/auth/login',
      query: { redirect: to.fullPath },
    })
  } else if (to.path.startsWith('/auth') && authStore.isAuthenticated) {
    // If user is authenticated and tries to access auth routes, redirect to dashboard
    next('/dashboard')
  } else {
    // Allow access to all other routes
    next()
  }
})

export default router
