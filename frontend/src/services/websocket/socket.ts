/**
 * WebSocket service using native browser WebSockets.
 * Connects to the backend WebSocket server at ws://localhost:8000/api/v1/ws?token=<token>
 */
export class SocketService {
  private ws: WebSocket | null = null
  private listeners: Map<string, Set<(data: any) => void>> = new Map()
  private reconnectAttempts = 0
  private maxReconnectAttempts = 5
  private reconnectTimeout = 5000
  private token: string | null = null

  connect(token: string): Promise<void> {
    this.token = token
    // Construct the native websocket URL (handling production / development)
    const baseApiUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'
    const wsBase = baseApiUrl.replace(/^http/, 'ws')
    const wsUrl = `${wsBase}/ws?token=${encodeURIComponent(token)}`
    
    return new Promise((resolve, reject) => {
      console.log('Connecting to WebSocket:', wsUrl)
      try {
        this.ws = new WebSocket(wsUrl)
      } catch (err) {
        reject(err)
        return
      }

      this.ws.onopen = () => {
        console.log('WebSocket connected successfully')
        this.reconnectAttempts = 0
        this.emitLocal('connect', null)
        resolve()
      }

      this.ws.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data)
          const { event: eventName, data } = payload
          if (eventName) {
            this.emitLocal(eventName, data)
          }
        } catch (err) {
          console.error('Error parsing WS message:', err)
        }
      }

      this.ws.onerror = (error) => {
        console.error('WebSocket connection error:', error)
        this.emitLocal('connect_error', error)
        reject(error)
      }

      this.ws.onclose = (event) => {
        console.log('WebSocket connection closed:', event.code, event.reason)
        this.emitLocal('disconnect', null)
        
        // Clean up and reconnect unless explicitly disconnected
        if (this.token) {
          this.handleReconnect()
        }
      }
    })
  }

  private handleReconnect() {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error('Max WebSocket reconnect attempts reached')
      return
    }
    this.reconnectAttempts++
    console.log(`Reconnecting in ${this.reconnectTimeout}ms (attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts})...`)
    setTimeout(() => {
      if (this.token) {
        this.connect(this.token).catch(() => {})
      }
    }, this.reconnectTimeout)
  }

  disconnect(): void {
    this.token = null
    if (this.ws) {
      this.ws.close()
      this.ws = null
    }
  }

  emit(event: string, data: unknown): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ event, data }))
    } else {
      console.warn('WebSocket is not open. Cannot emit event:', event)
    }
  }

  on(event: string, callback: (data: any) => void): void {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, new Set())
    }
    this.listeners.get(event)!.add(callback)
  }

  off(event: string, callback: (data: any) => void): void {
    const bucket = this.listeners.get(event)
    if (bucket) {
      bucket.delete(callback)
    }
  }

  private emitLocal(event: string, data: any): void {
    const bucket = this.listeners.get(event)
    if (bucket) {
      bucket.forEach((callback) => callback(data))
    }
  }

  // Helper presence & chat actions
  joinChat(chatId: string): void {
    this.emit('join_chat', { chatId })
  }

  leaveChat(chatId: string): void {
    this.emit('leave_chat', { chatId })
  }

  sendMessage(chatId: string, message: unknown): void {
    this.emit('send_message', { chatId, message })
  }

  setTyping(chatId: string, isTyping: boolean, recipientId?: string): void {
    this.emit('typing', { chat_id: chatId, is_typing: isTyping, recipient_id: recipientId })
  }

  setOnline(isOnline: boolean): void {
    this.emit('presence', { isOnline })
  }

  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN
  }
}

export const socketService = new SocketService()
