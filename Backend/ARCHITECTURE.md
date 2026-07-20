# Backend Architecture and Workflow

## 1. System Architecture

The backend is organized as a feature-first FastAPI service with clear separation between core infrastructure, feature modules, and runtime services.

```text
Frontend
  -> FastAPI REST + WebSocket API
     -> Auth middleware
     -> Feature routers (auth, users, friends, chat, notifications)
     -> Service layer
     -> SQLAlchemy models + PostgreSQL
     -> Redis cache + session/token blacklist
     -> WebSocket connection manager
```

### Core layers
- Core: configuration, security, middleware, cache abstraction
- Features: auth, users, friends, chat, notifications
- Data: PostgreSQL for persistence, Redis for cache and token-blacklist operations
- Real-time: WebSocket manager for typing indicators, online presence, and live message delivery

## 2. Authentication and Error Handling

### Auth middleware
- Public routes are explicitly whitelisted for health, auth, docs, and upload assets
- Protected routes require a Bearer token
- Token payload is validated, and the request context gets a user identity attached
- Revoked tokens are rejected via Redis-backed blacklist checks

### Error handling
- Validation errors return structured JSON with a clear `detail` payload
- Unexpected failures are normalized into a consistent server error response
- Startup and runtime checks do not crash the service if PostgreSQL or Redis is unavailable

## 3. Caching Strategy

### Cache responsibilities
- Cache frequently read data such as user lookup results, profile payloads, and notification lists
- Use Redis first, with an in-memory fallback during local development or transient failures
- Invalidate relevant cache entries after profile changes, friend request updates, and notification mutations

### Suggested cache keys
- `user:{user_id}`
- `user:search:{query}`
- `notifications:{user_id}`
- `friends:{user_id}`

## 4. Feature Workflow

### Search -> Friend request -> Notification -> Accept -> Chat
1. Search for a user by username
2. Send a friend request
3. Recipient receives a notification
4. Recipient accepts or rejects the request
5. On acceptance, both users can access the chat flow
6. Chat page opens and the WebSocket channel initializes for live messaging

### Chat and presence flow
- Typing events are broadcast to the recipient over WebSocket
- Last seen is surfaced from user presence data and can be displayed in the UI
- Message delivery and read states continue to be persisted in PostgreSQL

## 5. Server Health Contract

The health endpoint reports:
- `status`
- `version`
- `database.connected`
- `redis.connected`

This allows deployment monitoring and container health checks without relying on the full application stack being available.

## 6. Testing Strategy

### Implemented regression coverage
- Cache round-trip and invalidation
- Public-route auth bypass behavior
- Health endpoint runtime reporting
- Notification flow integration

### Recommended next tests
- Auth change-password flow
- Profile update flow
- Friend request acceptance/rejection flow
- WebSocket typing and message broadcast flow

## 7. Deployment and Scaling Notes

- Keep the API stateless where possible so multiple instances can be scaled horizontally
- Use Redis for shared cache and token invalidation
- Keep WebSocket connections lightweight and track them by user ID
- Add structured logging and metrics for request latency, auth failures, and message delivery events

