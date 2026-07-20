import { ref, onMounted, watch } from 'vue'

type Theme = 'light' | 'dark'

const currentTheme = ref<Theme>('light')

export const useTheme = () => {
  const initializeTheme = () => {
    // Get theme from localStorage or system preference
    const saved = localStorage.getItem('app-theme') as Theme | null
    
    if (saved) {
      currentTheme.value = saved
    } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
      currentTheme.value = 'dark'
    } else {
      currentTheme.value = 'light'
    }
    
    applyTheme(currentTheme.value)
  }

  const applyTheme = (theme: Theme) => {
    const root = document.documentElement
    
    if (theme === 'dark') {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }
    
    localStorage.setItem('app-theme', theme)
    currentTheme.value = theme
  }

  const toggleTheme = () => {
    const newTheme = currentTheme.value === 'dark' ? 'light' : 'dark'
    applyTheme(newTheme)
  }

  onMounted(() => {
    initializeTheme()
  })

  return {
    currentTheme,
    toggleTheme,
    applyTheme,
    initializeTheme,
  }
}
