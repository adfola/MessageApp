# SecureChat Frontend

A modern, secure chat application built with Vue 3, TypeScript, Vite, and Tailwind CSS.

## Features

✨ **Modern Architecture**
- Vue 3 with Composition API
- TypeScript for type safety
- Pinia for state management
- Vue Router for navigation
- Glassmorphism UI design
- Light blue theme

🔐 **Security**
- JWT token authentication
- Password reset flow
- Email verification
- Two-factor authentication ready
- Encrypted message support

💬 **Chat Features**
- Direct messaging
- Group chats
- Real-time updates via WebSocket
- Message reactions
- Typing indicators
- Read receipts
- User presence

👥 **Social Features**
- Friend requests and management
- User search
- Notifications
- User profiles
- Friend list management

## Project Structure

```
src/
├── app/                    # Application setup
│   ├── router/            # Vue Router configuration
│   ├── providers/         # App providers
│   └── layouts/           # Layout components (Auth, Dashboard, Settings)
├── pages/                 # Page components
│   ├── auth/             # Authentication pages
│   ├── chat/             # Chat pages
│   ├── profile/          # Profile pages
│   ├── search/           # Search pages
│   └── settings/         # Settings pages
├── features/            # Feature-specific logic
│   ├── auth/
│   ├── chat/
│   ├── friends/
│   ├── notifications/
│   ├── search/
│   └── profile/
├── services/            # API and external services
│   ├── api/             # API client and endpoints
│   ├── websocket/       # WebSocket service
│   ├── crypto/          # Encryption service
│   ├── storage/         # Storage service
│   └── uploads/         # File upload service
├── stores/              # Pinia stores
├── components/          # Reusable components
│   ├── ui/             # UI components (Button, Input, etc.)
│   ├── shared/         # Shared components
│   └── layouts/        # Layout components
├── composables/         # Reusable composition functions
├── types/              # TypeScript type definitions
├── utils/              # Utility functions
├── constants/          # Application constants
└── assets/             # Static assets
```

## Setup

### Prerequisites
- Node.js 18+
- pnpm 8+

### Installation

```bash
# Install dependencies
pnpm install

# Configure environment
cp .env.example .env.local
# Edit .env.local with your API endpoints
```

### Development

```bash
# Start development server
pnpm dev

# The app will be available at http://localhost:5173
```

### Build

```bash
# Build for production
pnpm build

# Preview production build
pnpm preview
```

## Environment Variables

Create `.env.local` in the project root:

```env
VITE_API_BASE_URL=http://localhost:8000/api
VITE_WS_BASE_URL=ws://localhost:8000/ws
```

## Technologies

### Frontend Framework
- **Vue 3** - Progressive JavaScript framework
- **TypeScript** - Type-safe JavaScript
- **Vite** - Next generation build tool

### State Management & Routing
- **Pinia** - Store management
- **Vue Router** - Client-side routing

### Data & API
- **Axios** - HTTP client
- **TanStack Query** - Data fetching and caching
- **Socket.io Client** - Real-time communication
- **Zod** - TypeScript-first schema validation

### UI & Styling
- **Tailwind CSS** - Utility-first CSS framework
- **shadcn-vue** - Reka UI components
- **Lucide Vue** - Beautiful icons
- **@vueuse/core** - Composition utilities

### Security
- **@simplewebauthn/browser** - WebAuthn/Passkeys support

## Key Features Implementation

### Authentication Flow
1. Login/Register with email and password
2. Email verification required
3. JWT token storage
4. Automatic token refresh
5. Password reset capability

### Chat System
- Real-time messaging via WebSocket
- Chat list with unread counts
- Direct and group chats
- Message reactions
- Typing indicators

### User Management
- Profile customization
- Friend requests and acceptance
- User search and discovery
- User blocking
- Online/offline presence

### Notifications
- Real-time notifications
- Mark as read functionality
- Notification types: messages, friend requests, system events

## API Integration

All API calls go through typed service modules:

```typescript
// Example: Send a message
const message = await messagesApi.sendMessage(chatId, content)

// Example: Send friend request
const request = await friendsApi.sendFriendRequest(userId)

// Example: Get notifications
const notifications = await notificationsApi.getNotifications()
```

## State Management

Using Pinia stores for centralized state:

```typescript
// Auth store
const authStore = useAuthStore()
authStore.login(credentials)
authStore.logout()

// Chat store
const chatStore = useChatStore()
chatStore.loadChats()
chatStore.selectChat(chatId)

// Message store
const messageStore = useMessageStore()
messageStore.sendMessage(chatId, content)
messageStore.loadMessages(chatId)
```

## Styling

The app uses Tailwind CSS with a light blue theme:
- Primary color: Blue (500-600)
- Glassmorphism effects
- Responsive design
- Dark mode ready

## Security Best Practices

✅ Implemented:
- HTTPS-only API calls
- JWT token storage in localStorage
- Password validation and strength requirements
- Email verification
- CSRF protection ready

⚠️ Additional recommendations:
- Use httpOnly cookies for tokens (backend-side)
- Implement rate limiting
- Enable CORS properly
- Add Content Security Policy headers
- Regular security audits

## Development Tips

### Adding a New Page
1. Create component in `src/pages/`
2. Add route in `src/app/router/index.ts`
3. Use existing stores for state management
4. Follow the component structure

### Adding API Endpoints
1. Create service in `src/services/api/`
2. Use `apiClient` for HTTP calls
3. Define types in `src/types/`
4. Use in Pinia store actions

### Creating Reusable Components
1. Place in `src/components/ui/` or `src/components/shared/`
2. Use TypeScript for props
3. Document component props and events
4. Example existing components in components directory

## Performance Optimizations

- Code splitting with dynamic imports
- Lazy-loaded routes
- Image optimization with avatars
- Efficient state management with Pinia
- WebSocket for real-time updates

## Browser Support

- Chrome/Edge: Latest versions
- Firefox: Latest versions
- Safari: Latest versions
- Mobile browsers: Latest versions

## Contributing

1. Follow the project structure
2. Use TypeScript for all code
3. Follow Tailwind CSS conventions
4. Test functionality before committing
5. Write clear commit messages

## License

MIT

## Support

For issues and questions:
- Create an issue in the repository
- Contact the development team
- Check documentation in `/docs`

---

**SecureChat** - A modern, secure chat application for the 21st century 🚀
