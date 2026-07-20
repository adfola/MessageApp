// Auth Types
export interface User {
  id: string
  email: string
  username: string
  display_name?: string | null
  first_name?: string | null
  last_name?: string | null
  bio?: string | null
  phone_number?: string | null
  status_text?: string | null
  public_key?: string | null
  avatar_url?: string | null
  is_active: boolean
  is_verified?: boolean
  is_online?: boolean
  last_seen?: string | null
  created_at?: string
  updated_at?: string
  isLoading?: boolean
}

export interface AuthToken {
  accessToken: string
  refreshToken: string
  tokenType: string
  expiresIn: number
  data?: unknown
}

export interface LoginRequest {
  username: string
  password: string
}

export interface ChangePasswordRequest {
  current_password: string
  new_password: string
}

export interface RegisterRequest {
  email: string
  password: string
  confirm_password: string
  username: string
  first_name?: string
  last_name?: string
}

export interface AuthState {
  user: User | null
  token: AuthToken | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
}

export interface UpdateProfileRequest {
  first_name?: string | null
  last_name?: string | null
  username?: string | null
  display_name?: string | null
  bio?: string | null
  phone_number?: string | null
  status_text?: string | null
  public_key?: string | null
}

export interface UserPublic {
  id: string
  username: string
  first_name?: string | null
  last_name?: string | null
  display_name?: string | null
  avatar_url?: string | null
  bio?: string | null
  status_text?: string | null
  public_key?: string | null
  last_seen?: string | null
  is_active?: boolean
  is_online?: boolean
}

// Chat Types
export interface Message {
  id: string
  senderId: string
  chatId: string
  content: string
  isEncrypted: boolean
  type: string
  attachments?: Attachment[]
  attachmentUrl?: string | null
  attachmentType?: string | null
  createdAt: string
  updatedAt: string
  isDeleted: boolean
  isPending?: boolean
  isFailed?: boolean
  reactions: MessageReaction[]
  isRead?: boolean
  readAt?: string | null
  isEdited?: boolean
  editedAt?: string | null
}

export interface Attachment {
  id: string
  url: string
  type: 'image' | 'file'
  name: string
  size: number
}

export interface MessageReaction {
  id: string
  userId: string
  emoji: string
  createdAt: string
}

export interface Chat {
  id: string
  name?: string
  type: 'direct' | 'group'
  participants: UserPublic[]
  lastMessage?: Message | null
  unreadCount: number
  createdAt: string
  updatedAt: string
  lastMessageAt?: string | null
}

export interface ChatMessage extends Message {
  sender: UserPublic
}

// Friend Types
export interface Friend {
  id: string
  user: UserPublic
  status: 'friend' | 'pending' | 'blocked'
  addedAt: string
}

export interface FriendRequest {
  id: string
  from: UserPublic
  to: UserPublic
  status: 'pending' | 'accepted' | 'rejected'
  createdAt: string
}

// Notification Types
export interface Notification {
  id: string
  userId: string
  type: 'message' | 'friend_request' | 'friend_accepted' | 'call' | 'system'
  title: string
  content: string
  relatedId?: string
  isRead: boolean
  createdAt: string
}

// Search Types
export interface SearchResult {
  users: UserPublic[]
  chats: Chat[]
  messages: Message[]
}

// WebSocket Event Types
export interface SocketEvent {
  type: string
  data: unknown
  timestamp: string
}

export interface UserPresenceEvent {
  userId: string
  isOnline: boolean
  lastSeen: string
}

export interface TypingEvent {
  chatId: string
  userId: string
  isTyping: boolean
}
