import { createApp } from 'vue'
import { createPinia } from 'pinia'
import './style.css'
import App from './App.vue'
import router from './app/router'
import { useAuthStore } from './stores/auth.store.ts' 

const app = createApp(App)

app.use(createPinia())
app.use(router)

// Initialize auth
const authStore = useAuthStore()
authStore.initializeAuth()

app.mount('#app')
