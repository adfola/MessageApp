<template>
  <div class="flex h-full overflow-hidden bg-slate-950">

    <!-- ── LEFT PANEL: Chat List ─────────────────────────────────────── -->
    <div
      :class="[
        'flex flex-col border-r border-white/10 bg-slate-900 transition-all duration-300 flex-shrink-0',
        activeChatId && isMobile ? 'hidden' : 'w-full md:w-80 lg:w-96',
      ]"
    >
      <!-- Header -->
      <div class="flex items-center justify-between px-4 py-4 border-b border-white/10 bg-slate-900/95">
        <h2 class="text-lg font-bold text-white flex items-center gap-2">
          <span class="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse inline-block"></span>
          Chats
        </h2>
        <button @click="showNewChatModal = true" class="p-2 text-slate-400 hover:text-sky-400 hover:bg-sky-500/10 rounded-xl transition-all" title="New chat">
          <Icon name="Edit" size="18" />
        </button>
      </div>

      <!-- Search -->
      <div class="px-3 py-3 border-b border-white/5">
        <div class="relative">
          <Icon name="Search" size="16" class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
          <input v-model="searchQuery" type="text" placeholder="Search chats..."
            class="w-full pl-9 pr-4 py-2 bg-slate-800 rounded-xl text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-sky-500/50 transition-all" />
        </div>
      </div>

      <!-- Chat List -->
      <div class="flex-1 overflow-y-auto scrollbar-thin">
        <div v-if="filteredChats.length === 0" class="flex flex-col items-center justify-center h-48 gap-3 text-slate-500 px-6 text-center">
          <Icon name="MessageCircle" size="40" class="text-slate-700" />
          <p class="text-sm">No chats yet.<br/>Start a conversation!</p>
          <button @click="showNewChatModal = true" class="px-4 py-2 bg-sky-500/20 text-sky-400 rounded-xl text-sm hover:bg-sky-500/30 transition-all">+ New Chat</button>
        </div>

        <button
          v-for="chat in filteredChats" :key="chat.id"
          @click="selectChat(chat.id)"
          :class="[
            'w-full px-4 py-3 flex items-center gap-3 transition-all text-left group border-l-4',
            activeChatId === chat.id ? 'bg-sky-500/10 border-sky-500' : 'hover:bg-white/5 border-transparent'
          ]"
        >
          <div class="relative flex-shrink-0">
            <img :src="getAvatarUrl(getChatPartner(chat))" class="w-12 h-12 rounded-full object-cover ring-2 ring-white/5" />
            <span v-if="getChatPartner(chat)?.is_active || getChatPartner(chat)?.is_online"
              class="absolute bottom-0.5 right-0.5 w-3 h-3 bg-emerald-500 rounded-full border-2 border-slate-900" />
          </div>
          <div class="flex-1 min-w-0">
            <div class="flex items-center justify-between">
              <span class="font-semibold text-sm text-slate-100 truncate">{{ chat.name || getDisplayName(getChatPartner(chat)) }}</span>
              <span class="text-[11px] text-slate-500 flex-shrink-0 ml-2">{{ chat.lastMessage ? formatTime(chat.lastMessage.createdAt) : '' }}</span>
            </div>
            <div class="flex items-center justify-between mt-0.5">
              <p v-if="isTypingInChat(chat.id)" class="text-xs text-emerald-400 italic animate-pulse truncate">typing...</p>
              <p v-else class="text-xs text-slate-500 truncate">{{ previewLastMessage(chat) }}</p>
              <span v-if="chat.unreadCount > 0"
                class="flex-shrink-0 ml-2 min-w-[20px] h-5 px-1.5 bg-emerald-500 text-white text-[11px] font-bold rounded-full flex items-center justify-center">
                {{ chat.unreadCount > 99 ? '99+' : chat.unreadCount }}
              </span>
            </div>
          </div>
        </button>
      </div>
    </div>

    <!-- ── RIGHT PANEL ── -->
    <div :class="['flex flex-col flex-1 overflow-hidden transition-all', !activeChatId && isMobile ? 'hidden' : 'flex']">

      <!-- ── Chat Open ── -->
      <template v-if="chatStore.currentChat">
        <!-- Chat Header -->
        <div class="flex items-center gap-3 px-4 py-3 border-b border-white/10 bg-slate-900/95 shadow-md flex-shrink-0">
          <button v-if="isMobile" @click="activeChatId = null; chatStore.currentChatId = null" class="p-2 text-slate-400 hover:text-white rounded-lg">
            <Icon name="ArrowLeft" size="20" />
          </button>

          <!-- Avatar + Status -->
          <div class="flex items-center gap-3 flex-1 min-w-0 cursor-pointer" @click="showProfilePanel = !showProfilePanel">
            <div class="relative">
              <img :src="getAvatarUrl(currentPartner)" class="w-10 h-10 rounded-full object-cover" />
              <span v-if="currentPartner?.is_active || currentPartner?.is_online"
                class="absolute bottom-0 right-0 w-3 h-3 bg-emerald-500 rounded-full border-2 border-slate-900" />
            </div>
            <div class="min-w-0">
              <h3 class="font-semibold text-white text-sm truncate">{{ chatStore.currentChat.name || getDisplayName(currentPartner) }}</h3>
              <p class="text-xs transition-all">
                <span v-if="isTypingInCurrentChat" class="text-emerald-400 italic animate-pulse">typing…</span>
                <span v-else-if="currentPartner?.is_active || currentPartner?.is_online" class="text-emerald-400">Online</span>
                <span v-else-if="currentPartner?.last_seen" class="text-slate-500">Last seen {{ formatLastSeen(currentPartner.last_seen) }}</span>
                <span v-else class="text-slate-500">Offline</span>
              </p>
            </div>
          </div>

          <!-- Header actions — NO call buttons per requirement -->
          <button @click="showProfilePanel = !showProfilePanel"
            class="p-2 text-slate-400 hover:text-white hover:bg-white/10 rounded-xl transition-all" title="Contact info">
            <Icon name="MoreVertical" size="18" />
          </button>
        </div>

        <!-- Messages Area -->
        <div ref="messagesContainer" class="flex-1 overflow-y-auto px-4 py-6 space-y-1 scrollbar-thin chat-bg">
          <div v-if="sortedMessages.length === 0" class="flex flex-col items-center justify-center h-full gap-3 text-slate-600">
            <Icon name="MessageCircle" size="52" />
            <p class="text-sm">No messages yet. Say hello! 👋</p>
          </div>

          <div v-for="(msg, idx) in sortedMessages" :key="msg.id"
            :class="['flex gap-2 items-end group', msg.senderId === authStore.user?.id ? 'justify-end' : 'justify-start']"
          >
            <!-- Partner avatar -->
            <img v-if="msg.senderId !== authStore.user?.id && (idx === 0 || sortedMessages[idx-1]?.senderId !== msg.senderId)"
              :src="getAvatarUrl(currentPartner)" class="w-7 h-7 rounded-full object-cover flex-shrink-0 mb-1" />
            <div v-else-if="msg.senderId !== authStore.user?.id" class="w-7 flex-shrink-0" />

            <!-- Bubble -->
            <div class="flex flex-col max-w-[72%]">
              <div
                :class="[
                  'relative px-4 py-2.5 rounded-2xl shadow-md text-sm leading-relaxed cursor-default',
                  msg.senderId === authStore.user?.id
                    ? 'bg-gradient-to-br from-sky-500 to-blue-600 text-white rounded-br-sm'
                    : 'bg-slate-800 text-slate-100 rounded-bl-sm',
                  msg.isPending ? 'opacity-60' : '',
                  msg.isFailed ? 'ring-2 ring-red-500/60' : '',
                ]"
                @contextmenu.prevent="openContextMenu($event, msg)"
              >
                <!-- Image -->
                <div v-if="msg.attachmentUrl && msg.attachmentType?.startsWith('image')" class="mb-2 -mx-2 -mt-1">
                  <img :src="msg.attachmentUrl" class="w-full max-w-xs rounded-xl object-cover cursor-pointer" @click="openImageViewer(msg.attachmentUrl!)" />
                </div>
                <!-- File -->
                <div v-else-if="msg.attachmentUrl" class="flex items-center gap-3 mb-2 p-2 bg-black/20 rounded-lg">
                  <Icon name="FileText" size="20" class="flex-shrink-0" />
                  <a :href="msg.attachmentUrl" target="_blank" class="text-xs underline truncate">View File</a>
                </div>
                <!-- Text -->
                <p v-if="msg.content" class="break-words whitespace-pre-wrap">{{ msg.content }}</p>

                <!-- Time + receipt -->
                <div :class="['flex items-center gap-1 mt-1 text-[10px] select-none', msg.senderId === authStore.user?.id ? 'justify-end text-sky-200/70' : 'justify-start text-slate-500']">
                  <span>{{ formatTime(msg.createdAt) }}</span>
                  <template v-if="msg.senderId === authStore.user?.id">
                    <Icon v-if="msg.isFailed" name="AlertCircle" size="12" class="text-red-400" />
                    <Icon v-else-if="msg.isPending" name="Clock" size="12" />
                    <Icon v-else-if="msg.isRead" name="CheckCheck" size="12" class="text-sky-300" />
                    <Icon v-else name="Check" size="12" />
                  </template>
                </div>
              </div>

              <!-- Reactions -->
              <div v-if="msg.reactions && msg.reactions.length > 0"
                :class="['flex flex-wrap gap-1 mt-1', msg.senderId === authStore.user?.id ? 'justify-end' : 'justify-start']">
                <button v-for="(count, emoji) in groupedReactions(msg)" :key="emoji"
                  @click="sendReaction(msg.id, String(emoji))"
                  class="flex items-center gap-1 px-2 py-0.5 bg-slate-800 hover:bg-slate-700 border border-white/10 rounded-full text-xs transition-all">
                  {{ emoji }} <span class="text-slate-400">{{ count }}</span>
                </button>
              </div>
            </div>

            <!-- React hover btn -->
            <button v-if="msg.senderId !== authStore.user?.id"
              @click.stop="openEmojiPickerFor(msg)"
              class="opacity-0 group-hover:opacity-100 p-1.5 text-slate-500 hover:text-slate-300 transition-all self-center">
              <Icon name="Smile" size="14" />
            </button>
          </div>

          <!-- Typing dots -->
          <div v-if="isTypingInCurrentChat" class="flex items-end gap-2">
            <img :src="getAvatarUrl(currentPartner)" class="w-7 h-7 rounded-full object-cover" />
            <div class="bg-slate-800 px-4 py-3 rounded-2xl rounded-bl-sm shadow-md flex gap-1 items-center">
              <span class="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.3s]"></span>
              <span class="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:-0.15s]"></span>
              <span class="w-2 h-2 bg-slate-400 rounded-full animate-bounce"></span>
            </div>
          </div>
        </div>

        <!-- ── Input Bar ── -->
        <div class="px-4 py-3 border-t border-white/10 bg-slate-900/95 flex-shrink-0 relative">
          <!-- File preview -->
          <div v-if="attachedFile" class="flex items-center gap-3 mb-3 p-2 bg-slate-800 rounded-xl">
            <img v-if="attachedFilePreview" :src="attachedFilePreview" class="w-10 h-10 rounded-lg object-cover" />
            <Icon v-else name="FileText" size="20" class="text-sky-400" />
            <span class="text-xs text-slate-300 flex-1 truncate">{{ attachedFile.name }}</span>
            <button @click="clearAttachment" class="text-slate-500 hover:text-red-400 transition-all"><Icon name="X" size="16" /></button>
          </div>

          <!-- Emoji Picker Panel (full emoji-mart component) -->
          <div v-if="showEmojiPicker || reactionPickerMsg"
            class="absolute bottom-full left-4 z-50 mb-2 shadow-2xl rounded-2xl overflow-hidden border border-white/10"
            @click.stop
          >
            <EmojiPicker
              :native="true"
              theme="dark"
              :hide-search="false"
              :hide-group-names="false"
              :disable-skin-tones="false"
              @select="onEmojiSelect"
            />
          </div>

          <div class="flex items-end gap-2">
            <!-- Attachment -->
            <label class="p-2.5 text-slate-400 hover:text-sky-400 hover:bg-sky-500/10 rounded-xl cursor-pointer transition-all flex-shrink-0">
              <Icon name="Paperclip" size="20" />
              <input ref="fileInput" type="file" accept="image/*,application/pdf,.doc,.docx,.txt,.zip" class="hidden" @change="handleFileAttach" />
            </label>

            <!-- Emoji toggle -->
            <button @click.stop="showEmojiPicker = !showEmojiPicker; reactionPickerMsg = null"
              class="p-2.5 text-slate-400 hover:text-yellow-400 hover:bg-yellow-500/10 rounded-xl transition-all flex-shrink-0">
              <Icon name="Smile" size="20" />
            </button>

            <!-- Text area -->
            <div class="flex-1 relative">
              <textarea ref="textInput" v-model="messageInput" rows="1" placeholder="Message..."
                @keydown.enter.exact.prevent="sendMessage"
                @keydown.shift.enter.prevent="messageInput += '\n'"
                @input="handleTypingInput"
                class="w-full px-4 py-2.5 bg-slate-800 text-slate-100 placeholder-slate-500 rounded-xl resize-none focus:outline-none focus:ring-2 focus:ring-sky-500/50 transition-all text-sm max-h-32 overflow-y-auto"
                style="min-height: 42px"
              />
            </div>

            <!-- Send -->
            <button @click="sendMessage" :disabled="!messageInput.trim() && !attachedFile"
              :class="[
                'p-2.5 rounded-xl transition-all flex-shrink-0 shadow-md',
                (messageInput.trim() || attachedFile)
                  ? 'bg-gradient-to-br from-sky-500 to-blue-600 text-white hover:shadow-sky-500/25 hover:shadow-lg hover:scale-105'
                  : 'bg-slate-800 text-slate-600 cursor-not-allowed'
              ]">
              <Icon name="Send" size="18" />
            </button>
          </div>
        </div>
      </template>

      <!-- ── No Chat Selected ── -->
      <template v-else>
        <div class="flex-1 flex flex-col items-center justify-center gap-6 text-slate-600 p-8">
          <div class="w-24 h-24 rounded-full bg-slate-800 flex items-center justify-center shadow-xl">
            <Icon name="MessageSquare" size="40" class="text-sky-500/50" />
          </div>
          <div class="text-center">
            <h3 class="text-xl font-semibold text-slate-400 mb-2">Your messages are private</h3>
            <p class="text-sm text-slate-600 max-w-xs">Select a conversation or start a new chat with a friend.</p>
          </div>
          <button @click="showNewChatModal = true"
            class="px-6 py-3 bg-gradient-to-br from-sky-500 to-blue-600 text-white rounded-2xl font-semibold shadow-lg hover:shadow-xl transition-all">
            Start New Chat
          </button>
        </div>
      </template>
    </div>

    <!-- ── PROFILE / CONTACT INFO PANEL ── -->
    <transition name="slide-in-right">
      <div v-if="showProfilePanel && chatStore.currentChat"
        class="w-72 border-l border-white/10 bg-slate-900 flex-shrink-0 flex flex-col overflow-y-auto">
        <!-- Header -->
        <div class="flex items-center justify-between px-4 py-4 border-b border-white/10">
          <h3 class="font-semibold text-white text-sm">Contact Info</h3>
          <button @click="showProfilePanel = false" class="p-1 text-slate-500 hover:text-white rounded-lg transition-all">
            <Icon name="X" size="18" />
          </button>
        </div>

        <!-- Avatar + Name -->
        <div class="flex flex-col items-center p-6 gap-3">
          <img :src="getAvatarUrl(currentPartner)" class="w-24 h-24 rounded-full object-cover ring-4 ring-sky-500/20 shadow-xl" />
          <div class="text-center">
            <h4 class="text-lg font-bold text-white">{{ getDisplayName(currentPartner) }}</h4>
            <p class="text-sm text-slate-500">@{{ currentPartner?.username }}</p>
          </div>
          <div class="flex items-center gap-2 px-3 py-1.5 bg-slate-800 rounded-full text-xs">
            <span :class="currentPartner?.is_active || currentPartner?.is_online ? 'bg-emerald-500' : 'bg-slate-500'" class="w-2 h-2 rounded-full" />
            <span v-if="currentPartner?.is_active || currentPartner?.is_online" class="text-emerald-400">Online now</span>
            <span v-else-if="currentPartner?.last_seen" class="text-slate-400">Last seen {{ formatLastSeen(currentPartner.last_seen) }}</span>
            <span v-else class="text-slate-400">Offline</span>
          </div>
        </div>

        <!-- Details -->
        <div class="px-4 space-y-3">
          <div v-if="currentPartner?.status_text" class="p-3 bg-slate-800 rounded-xl">
            <p class="text-xs text-slate-500 mb-1 uppercase tracking-wider">Status</p>
            <p class="text-sm text-slate-200">{{ currentPartner.status_text }}</p>
          </div>
          <div v-if="currentPartner?.bio" class="p-3 bg-slate-800 rounded-xl">
            <p class="text-xs text-slate-500 mb-1 uppercase tracking-wider">About</p>
            <p class="text-sm text-slate-200 italic">{{ currentPartner.bio }}</p>
          </div>
        </div>

        <!-- Danger Actions -->
        <div class="px-4 mt-6 pb-6 space-y-2">
          <button @click="handleArchiveChat"
            class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium text-slate-300 hover:bg-white/5 transition-all text-left">
            <Icon name="Archive" size="16" class="text-slate-500" />
            {{ isArchived ? 'Unarchive Chat' : 'Archive Chat' }}
          </button>
          <button @click="showClearChatConfirm = true"
            class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium text-amber-400 hover:bg-amber-500/10 transition-all text-left">
            <Icon name="Trash2" size="16" />
            Clear Chat
          </button>
          <button @click="handleBlockUser"
            class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium text-red-400 hover:bg-red-500/10 transition-all text-left">
            <Icon name="Ban" size="16" />
            {{ isBlocked ? 'Unblock User' : 'Block User' }}
          </button>
        </div>
      </div>
    </transition>

    <!-- ── NEW CHAT MODAL ── -->
    <transition name="fade">
      <div v-if="showNewChatModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm px-4">
        <div class="bg-slate-900 border border-white/10 rounded-2xl w-full max-w-md shadow-2xl overflow-hidden">
          <div class="flex items-center justify-between px-5 py-4 border-b border-white/10">
            <h3 class="font-bold text-white">New Chat — Your Friends</h3>
            <button @click="showNewChatModal = false" class="p-1 text-slate-500 hover:text-white transition-all"><Icon name="X" size="20" /></button>
          </div>
          <div class="px-4 py-3 border-b border-white/5">
            <div class="relative">
              <Icon name="Search" size="15" class="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
              <input v-model="friendSearchQuery" type="text" placeholder="Search friends..."
                class="w-full pl-9 pr-4 py-2 bg-slate-800 rounded-xl text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-sky-500/50" />
            </div>
          </div>
          <div class="max-h-72 overflow-y-auto">
            <div v-if="friendStore.isLoading" class="flex items-center justify-center py-8">
              <div class="w-6 h-6 border-2 border-sky-500 border-t-transparent rounded-full animate-spin"></div>
            </div>
            <div v-else-if="filteredFriends.length === 0" class="py-8 text-center text-slate-500 text-sm">
              <Icon name="Users" size="36" class="mx-auto mb-2 text-slate-700" />
              No friends found.
            </div>
            <button v-for="friend in filteredFriends" :key="friend.id" @click="startChatWithFriend(friend)"
              :disabled="startingChat" class="w-full flex items-center gap-3 px-5 py-3 hover:bg-white/5 transition-all text-left disabled:opacity-50">
              <div class="relative flex-shrink-0">
                <img :src="getAvatarUrl(friend.user)" class="w-10 h-10 rounded-full object-cover" />
                <span v-if="friend.user.is_online || friend.user.is_active"
                  class="absolute bottom-0 right-0 w-2.5 h-2.5 bg-emerald-500 rounded-full border-2 border-slate-900" />
              </div>
              <div class="flex-1 min-w-0">
                <p class="font-semibold text-sm text-slate-100 truncate">{{ getDisplayName(friend.user) }}</p>
                <p class="text-xs text-slate-500 truncate">@{{ friend.user.username }}</p>
              </div>
              <Icon name="MessageSquare" size="16" class="text-slate-600" />
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- ── CLEAR CHAT CONFIRM ── -->
    <transition name="fade">
      <div v-if="showClearChatConfirm" class="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm px-4">
        <div class="bg-slate-900 border border-white/10 rounded-2xl w-full max-w-sm shadow-2xl p-6">
          <div class="flex items-center gap-3 mb-4">
            <div class="w-12 h-12 rounded-full bg-amber-500/20 flex items-center justify-center">
              <Icon name="Trash2" size="22" class="text-amber-400" />
            </div>
            <div>
              <h3 class="font-bold text-white">Clear Chat?</h3>
              <p class="text-xs text-slate-400">This deletes all messages for both parties.</p>
            </div>
          </div>
          <div class="flex gap-3">
            <button @click="showClearChatConfirm = false" class="flex-1 px-4 py-2.5 bg-slate-800 text-slate-300 rounded-xl text-sm font-medium hover:bg-slate-700 transition-all">Cancel</button>
            <button @click="handleClearChat" :disabled="clearingChat"
              class="flex-1 px-4 py-2.5 bg-amber-500 text-white rounded-xl text-sm font-medium hover:bg-amber-600 transition-all disabled:opacity-50 flex items-center justify-center gap-2">
              <Icon v-if="clearingChat" name="Loader" size="14" class="animate-spin" />
              {{ clearingChat ? 'Clearing...' : 'Clear All Messages' }}
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- Context menu -->
    <div v-if="contextMenu.visible" :style="{ top: contextMenu.y + 'px', left: contextMenu.x + 'px' }"
      class="fixed z-50 bg-slate-800 border border-white/10 rounded-xl shadow-2xl py-1 min-w-36" @click.stop>
      <button @click="openEmojiPickerFor(contextMenu.msg!); closeContextMenu()"
        class="w-full px-4 py-2.5 text-left text-sm text-slate-200 hover:bg-white/10 flex items-center gap-2">
        <Icon name="Smile" size="14" /> React
      </button>
      <button v-if="contextMenu.msg?.senderId === authStore.user?.id"
        @click="deleteMsg(contextMenu.msg!); closeContextMenu()"
        class="w-full px-4 py-2.5 text-left text-sm text-red-400 hover:bg-red-500/10 flex items-center gap-2">
        <Icon name="Trash2" size="14" /> Delete
      </button>
      <button @click="copyText(contextMenu.msg?.content || ''); closeContextMenu()"
        class="w-full px-4 py-2.5 text-left text-sm text-slate-200 hover:bg-white/10 flex items-center gap-2">
        <Icon name="Copy" size="14" /> Copy
      </button>
    </div>

    <!-- Image viewer -->
    <div v-if="viewingImage" class="fixed inset-0 z-50 bg-black/90 flex items-center justify-center" @click="viewingImage = null">
      <img :src="viewingImage" class="max-w-full max-h-full rounded-xl shadow-2xl object-contain" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue'
import { useChatStore } from '@/stores/chat'
import { useMessageStore } from '@/stores/message'
import { useAuthStore } from '@/stores/auth.store'
import { useFriendStore } from '@/stores/friend'
import { formatTime } from '@/utils'
import { socketService } from '@/services/websocket/socket'
import { chatsApi } from '@/services/api/chats'
import Icon from '@/components/ui/Icon.vue'
import type { Message, Friend, UserPublic, Chat } from '@/types'

// Emoji picker — dynamically import to avoid SSR issues
let EmojiPicker: any = null
import('vue3-emoji-picker').then((mod) => {
  EmojiPicker = mod.default
}).catch(() => {
  console.warn('vue3-emoji-picker not available, using fallback')
})
// @ts-ignore
import 'vue3-emoji-picker/css'

const chatStore = useChatStore()
const messageStore = useMessageStore()
const authStore = useAuthStore()
const friendStore = useFriendStore()

// ── State ──
const searchQuery = ref('')
const friendSearchQuery = ref('')
const messageInput = ref('')
const showProfilePanel = ref(false)
const showNewChatModal = ref(false)
const showEmojiPicker = ref(false)
const reactionPickerMsg = ref<Message | null>(null)
const startingChat = ref(false)
const clearingChat = ref(false)
const showClearChatConfirm = ref(false)
const isBlocked = ref(false)
const isArchived = ref(false)
const attachedFile = ref<File | null>(null)
const attachedFilePreview = ref<string | null>(null)
const viewingImage = ref<string | null>(null)
const activeChatId = ref<string | null>(null)
const messagesContainer = ref<HTMLElement | null>(null)
const textInput = ref<HTMLTextAreaElement | null>(null)
let typingTimeout: ReturnType<typeof setTimeout> | null = null
let isTypingActive = false

const contextMenu = ref<{ visible: boolean; x: number; y: number; msg: Message | null }>({
  visible: false, x: 0, y: 0, msg: null
})

const isMobile = ref(window.innerWidth < 768)
const onResize = () => { isMobile.value = window.innerWidth < 768 }

// ── Computed ──
// Sort messages strictly by createdAt timestamp
const sortedMessages = computed(() => {
  const chatId = chatStore.currentChatId
  if (!chatId) return []
  const msgs = messageStore.getMessagesForChat(chatId)
  return [...msgs].sort((a, b) => new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime())
})

const filteredChats = computed(() => {
  const q = searchQuery.value.toLowerCase()
  return chatStore.chats.filter((chat) => {
    const partner = getChatPartner(chat)
    const name = chat.name || getDisplayName(partner)
    return name.toLowerCase().includes(q)
  })
})

const filteredFriends = computed(() => {
  const q = friendSearchQuery.value.toLowerCase()
  return (friendStore.friends || []).filter((f) => {
    const name = getDisplayName(f.user)
    return name.toLowerCase().includes(q) || (f.user.username || '').toLowerCase().includes(q)
  })
})

const currentPartner = computed((): UserPublic | null => {
  if (!chatStore.currentChat) return null
  return chatStore.currentChat.participants.find((p) => p.id !== authStore.user?.id)
    || chatStore.currentChat.participants[0] || null
})

const isTypingInCurrentChat = computed(() => {
  if (!chatStore.currentChatId || !currentPartner.value) return false
  const typing = chatStore.typingUsers[chatStore.currentChatId]
  return typing && typing[currentPartner.value.id] === true
})

const isTypingInChat = (chatId: string) => {
  const typing = chatStore.typingUsers[chatId]
  if (!typing) return false
  return Object.entries(typing).some(([uid, isTyping]) => isTyping && uid !== authStore.user?.id)
}

// ── Helpers ──
const getChatPartner = (chat: Chat): UserPublic | null =>
  chat.participants.find((p) => p.id !== authStore.user?.id) || chat.participants[0] || null

const getDisplayName = (user: UserPublic | null | undefined): string => {
  if (!user) return 'User'
  if (user.first_name || user.last_name) return [user.first_name, user.last_name].filter(Boolean).join(' ')
  return user.display_name || user.username || 'User'
}

const getAvatarUrl = (user: UserPublic | null | undefined): string => {
  if (!user) return `https://ui-avatars.com/api/?name=User&background=0f172a&color=94a3b8`
  const url = user.avatar_url
  if (url) {
    if (url.startsWith('http://') || url.startsWith('https://')) return url
    const origin = import.meta.env.VITE_API_BASE_URL ? new URL(import.meta.env.VITE_API_BASE_URL).origin : 'http://localhost:8000'
    return `${origin}${url}`
  }
  const name = getDisplayName(user)
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(name)}&background=0f172a&color=94a3b8&bold=true`
}

const formatLastSeen = (lastSeen: string): string => {
  if (!lastSeen) return 'a while ago'
  const date = new Date(lastSeen)
  const diffMs = Date.now() - date.getTime()
  const diffMins = Math.floor(diffMs / 60000)
  if (diffMins < 1) return 'just now'
  if (diffMins < 60) return `${diffMins}m ago`
  const diffHrs = Math.floor(diffMins / 60)
  if (diffHrs < 24) return `${diffHrs}h ago`
  return date.toLocaleDateString()
}

const previewLastMessage = (chat: Chat): string => {
  const content = chat.lastMessage?.content
  if (!content) return 'No messages yet'
  // Don't show raw e2ee ciphertext — just show "Message"
  if (content.startsWith('e2ee:')) return 'Message'
  return content
}

const groupedReactions = (msg: Message): Record<string, number> => {
  const groups: Record<string, number> = {}
  if (!msg.reactions) return groups
  for (const r of msg.reactions) { groups[r.emoji] = (groups[r.emoji] || 0) + 1 }
  return groups
}

// ── Lifecycle ──
onMounted(async () => {
  window.addEventListener('resize', onResize)
  window.addEventListener('click', closePickersOnOutside)
  document.addEventListener('keydown', onKeydown)
  await chatStore.loadChats()
  await friendStore.loadFriends()
})

onUnmounted(() => {
  window.removeEventListener('resize', onResize)
  window.removeEventListener('click', closePickersOnOutside)
  document.removeEventListener('keydown', onKeydown)
  stopTyping()
})

const onKeydown = (e: KeyboardEvent) => {
  if (e.key === 'Escape') {
    closeContextMenu()
    showEmojiPicker.value = false
    reactionPickerMsg.value = null
    showProfilePanel.value = false
    showClearChatConfirm.value = false
  }
}

const closePickersOnOutside = () => {
  showEmojiPicker.value = false
  reactionPickerMsg.value = null
  closeContextMenu()
}

// ── Chat actions ──
const selectChat = async (chatId: string) => {
  activeChatId.value = chatId
  showProfilePanel.value = false
  isArchived.value = false
  isBlocked.value = false
  await chatStore.selectChat(chatId)
  await messageStore.loadMessages(chatId)
  await nextTick()
  scrollToBottom()
}

const startChatWithFriend = async (friend: Friend) => {
  startingChat.value = true
  try {
    const chat = await chatStore.createDirectChat(friend.user.id)
    showNewChatModal.value = false
    if (chat) await selectChat(chat.id)
  } catch (err) {
    console.error('Failed to start chat:', err)
  } finally {
    startingChat.value = false
  }
}

// ── Send message ──
const sendMessage = async () => {
  const text = messageInput.value.trim()
  if (!text && !attachedFile.value) return
  if (!chatStore.currentChatId) return

  const fileToSend = attachedFile.value
  // Clear input immediately for zero-latency feel
  messageInput.value = ''
  clearAttachment()
  stopTyping()
  showEmojiPicker.value = false
  if (textInput.value) textInput.value.style.height = '42px'

  try {
    await messageStore.sendMessage(chatStore.currentChatId, text, fileToSend ? [fileToSend] : undefined)
    await nextTick()
    scrollToBottom()
  } catch (err) {
    console.error('Failed to send:', err)
  }
}

const handleTypingInput = () => {
  if (!chatStore.currentChatId) return
  if (textInput.value) {
    textInput.value.style.height = '42px'
    textInput.value.style.height = Math.min(textInput.value.scrollHeight, 128) + 'px'
  }
  if (!isTypingActive) {
    isTypingActive = true
    socketService.setTyping(chatStore.currentChatId, true, currentPartner.value?.id)
  }
  if (typingTimeout) clearTimeout(typingTimeout)
  typingTimeout = setTimeout(() => stopTyping(), 2500)
}

const stopTyping = () => {
  if (isTypingActive && chatStore.currentChatId) {
    socketService.setTyping(chatStore.currentChatId, false, currentPartner.value?.id)
    isTypingActive = false
  }
  if (typingTimeout) { clearTimeout(typingTimeout); typingTimeout = null }
}

// ── File attach ──
const handleFileAttach = (e: Event) => {
  const file = (e.target as HTMLInputElement).files?.[0]
  if (!file) return
  attachedFile.value = file
  if (file.type.startsWith('image/')) {
    const reader = new FileReader()
    reader.onload = (ev) => { attachedFilePreview.value = ev.target?.result as string }
    reader.readAsDataURL(file)
  } else {
    attachedFilePreview.value = null
  }
}

const clearAttachment = () => { attachedFile.value = null; attachedFilePreview.value = null }

// ── Emoji ──
const onEmojiSelect = (emoji: any) => {
  if (reactionPickerMsg.value) {
    // Reaction mode
    sendReaction(reactionPickerMsg.value.id, emoji.i || emoji.native || emoji)
    reactionPickerMsg.value = null
  } else {
    // Insert into message
    messageInput.value += emoji.i || emoji.native || emoji
    textInput.value?.focus()
  }
  showEmojiPicker.value = false
}

const openEmojiPickerFor = (msg: Message) => {
  reactionPickerMsg.value = reactionPickerMsg.value?.id === msg.id ? null : msg
  showEmojiPicker.value = false
}

// ── Reactions ──
const sendReaction = async (messageId: string, emoji: string) => {
  reactionPickerMsg.value = null
  if (!chatStore.currentChatId) return
  try { await chatsApi.addReaction(messageId, emoji) } catch (err) { console.error('Reaction failed:', err) }
}

// ── Context menu ──
const openContextMenu = (event: MouseEvent, msg: Message) => {
  contextMenu.value = { visible: true, x: event.clientX, y: event.clientY, msg }
}
const closeContextMenu = () => { contextMenu.value = { ...contextMenu.value, visible: false, msg: null } }

const deleteMsg = async (msg: Message) => {
  if (!chatStore.currentChatId) return
  try { await messageStore.deleteMessage(chatStore.currentChatId, msg.id) } catch {}
}

const copyText = (text: string) => navigator.clipboard.writeText(text)

// ── Clear / Archive / Block ──
const handleClearChat = async () => {
  if (!chatStore.currentChatId) return
  clearingChat.value = true
  try {
    await chatsApi.clearChat(chatStore.currentChatId)
    messageStore.clearMessages(chatStore.currentChatId)
    const chat = chatStore.chats.find((c) => c.id === chatStore.currentChatId)
    if (chat) chat.lastMessage = null
    showClearChatConfirm.value = false
    showProfilePanel.value = false
  } catch (err) {
    console.error('Failed to clear chat:', err)
  } finally {
    clearingChat.value = false
  }
}

const handleArchiveChat = async () => {
  if (!chatStore.currentChatId) return
  try {
    const newArchived = !isArchived.value
    await chatsApi.archiveChat(chatStore.currentChatId, newArchived)
    isArchived.value = newArchived
    if (newArchived) {
      chatStore.chats = chatStore.chats.filter((c) => c.id !== chatStore.currentChatId)
      activeChatId.value = null
      chatStore.currentChatId = null
      showProfilePanel.value = false
    }
  } catch (err) {
    console.error('Failed to archive chat:', err)
  }
}

const handleBlockUser = async () => {
  if (!currentPartner.value) return
  try {
    const newBlocked = !isBlocked.value
    await chatsApi.blockUser(currentPartner.value.id, newBlocked)
    isBlocked.value = newBlocked
  } catch (err) {
    console.error('Failed to block user:', err)
  }
}

// ── Image viewer ──
const openImageViewer = (url: string) => { viewingImage.value = url }

// ── Scroll ──
const scrollToBottom = () => {
  if (messagesContainer.value) messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
}

watch(sortedMessages, async () => {
  await nextTick()
  // Only auto-scroll if already near bottom
  const el = messagesContainer.value
  if (el && el.scrollHeight - el.scrollTop - el.clientHeight < 120) {
    scrollToBottom()
  }
}, { deep: false })
</script>

<style scoped>
.chat-bg {
  background-color: #0b1120;
  background-image: url("data:image/svg+xml,%3Csvg width='40' height='40' xmlns='http://www.w3.org/2000/svg'%3E%3Cdefs%3E%3Cpattern id='g' width='40' height='40' patternUnits='userSpaceOnUse'%3E%3Cpath d='M 0 10 L 40 10 M 10 0 L 10 40' fill='none' stroke='%23ffffff04' stroke-width='1'/%3E%3C/pattern%3E%3C/defs%3E%3Crect width='100%25' height='100%25' fill='url(%23g)'/%3E%3C/svg%3E");
}
.scrollbar-thin { scrollbar-width: thin; scrollbar-color: rgba(255,255,255,0.1) transparent; }
.scrollbar-thin::-webkit-scrollbar { width: 5px; }
.scrollbar-thin::-webkit-scrollbar-track { background: transparent; }
.scrollbar-thin::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 10px; }
.slide-in-right-enter-active, .slide-in-right-leave-active { transition: transform 0.25s cubic-bezier(0.4,0,0.2,1), opacity 0.25s; }
.slide-in-right-enter-from, .slide-in-right-leave-to { transform: translateX(100%); opacity: 0; }
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
