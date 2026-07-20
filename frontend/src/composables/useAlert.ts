import { ref, readonly } from 'vue'

export type AlertVariant = 'success' | 'error' | 'info'

export interface AlertItem {
  id: number
  title: string
  message: string
  variant: AlertVariant
}

const alerts = ref<AlertItem[]>([])
let nextId = 0

export function useAlert() {
  const showAlert = (title: string, message: string, variant: AlertVariant = 'info') => {
    const id = ++nextId
    alerts.value = [{ id, title, message, variant }, ...alerts.value].slice(0, 4)
    return id
  }

  const dismissAlert = (id: number) => {
    alerts.value = alerts.value.filter((alert) => alert.id !== id)
  }

  return {
    alerts: readonly(alerts),
    showAlert,
    dismissAlert,
  }
}
