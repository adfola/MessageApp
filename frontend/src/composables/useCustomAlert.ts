import { ref } from 'vue'

export interface CustomAlertState {
  show: boolean
  title: string
  message: string
  isConfirm: boolean
  resolve: ((value: boolean) => void) | null
}

const alertState = ref<CustomAlertState>({
  show: false,
  title: '',
  message: '',
  isConfirm: false,
  resolve: null,
})

export function useCustomAlert() {
  const showAlert = (title: string, message: string): Promise<boolean> => {
    alertState.value = {
      show: true,
      title,
      message,
      isConfirm: false,
      resolve: null,
    }
    return Promise.resolve(true)
  }

  const showConfirm = (title: string, message: string): Promise<boolean> => {
    return new Promise((resolve) => {
      alertState.value = {
        show: true,
        title,
        message,
        isConfirm: true,
        resolve,
      }
    })
  }

  const handleAction = (status: boolean) => {
    alertState.value.show = false
    if (alertState.value.resolve) {
      alertState.value.resolve(status)
      alertState.value.resolve = null
    }
  }

  return {
    alertState,
    showAlert,
    showConfirm,
    handleAction,
  }
}
