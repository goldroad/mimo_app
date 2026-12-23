<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted } from "vue";
import { Send, Loader2, Sparkles, RotateCcw, Copy, Check, Clock, Plus, Trash2, X, ChevronLeft, ChevronRight } from "lucide-vue-next";
import { marked } from "marked";
import { chatCompletionStream, resolveModel } from "../api/client";

const activeModel = computed(() =>
  resolveModel("mimo-v2.6-pro", [
    "mimo-v2.6-pro",
    "mimo-v2.6-flash",
    "mimo-v2.6-pro-ultraspeed",
  ])
);

// 配置marked：启用换行符解析
marked.setOptions({ breaks: true, gfm: true });

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  reasoning?: string;
  timestamp: Date;
}

interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  createdAt: string;
  updatedAt: string;
}

const HISTORY_KEY = "mimo_chat_conversations";
const CURRENT_KEY = "mimo_chat_current_id";

const conversations = ref<Conversation[]>([]);
const currentConversationId = ref("");
const messages = ref<Message[]>([]);
const input = ref("");
const loading = ref(false);
const copied = ref<string | null>(null);
const showHistory = ref(false);
const showReasoning = ref(false);
const previewImage = ref<string | null>(null);

// 渲染markdown内容
const renderMarkdown = (text: string): string => {
  try { return marked.parse(text) as string; } catch { return text; }
};
const openPreview = (src: string) => { previewImage.value = src; };
const closePreview = () => { previewImage.value = null; };

const scrollToBottom = async () => {
  await nextTick();
  const container = document.getElementById("chat-messages");
  if (container) container.scrollTop = container.scrollHeight;
};

const generateId = () => Math.random().toString(36).substr(2, 9);

const now = () => new Date().toISOString();

const loadFromStorage = () => {
  try {
    const saved = localStorage.getItem(HISTORY_KEY);
    if (saved) conversations.value = JSON.parse(saved);
  } catch {}
  const cid = localStorage.getItem(CURRENT_KEY);
  if (cid && conversations.value.find((c) => c.id === cid)) {
    currentConversationId.value = cid;
    messages.value = conversations.value.find((c) => c.id === cid)!.messages.map((m) => ({ ...m, timestamp: new Date(m.timestamp) }));
  }
};

const saveToStorage = () => {
  const conv = conversations.value.find((c) => c.id === currentConversationId.value);
  if (conv) {
    conv.messages = messages.value;
    conv.updatedAt = now();
    if (messages.value.length > 0 && conv.title === "新对话") {
      const firstUser = messages.value.find((m) => m.role === "user");
      conv.title = firstUser ? firstUser.content.substring(0, 30) : "新对话";
    }
  }
  localStorage.setItem(HISTORY_KEY, JSON.stringify(conversations.value));
  localStorage.setItem(CURRENT_KEY, currentConversationId.value);
};

const newConversation = () => {
  const id = generateId();
  const conv: Conversation = { id, title: "新对话", messages: [], createdAt: now(), updatedAt: now() };
  conversations.value.unshift(conv);
  currentConversationId.value = id;
  messages.value = [];
  saveToStorage();
};

const loadConversation = (conv: Conversation) => {
  currentConversationId.value = conv.id;
  messages.value = conv.messages.map((m) => ({ ...m, timestamp: new Date(m.timestamp) }));
  showHistory.value = false;
  localStorage.setItem(CURRENT_KEY, conv.id);
};

const deleteConversation = (id: string) => {
  conversations.value = conversations.value.filter((c) => c.id !== id);
  if (currentConversationId.value === id) {
    if (conversations.value.length > 0) {
      loadConversation(conversations.value[0]);
    } else {
      newConversation();
    }
  }
  localStorage.setItem(HISTORY_KEY, JSON.stringify(conversations.value));
};

const formatDate = (iso: string) => {
  const d = new Date(iso);
  return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours().toString().padStart(2, "0")}:${d.getMinutes().toString().padStart(2, "0")}`;
};

onMounted(() => {
  loadFromStorage();
  if (!currentConversationId.value) newConversation();
});

watch(() => messages.value.length, () => { saveToStorage(); });
watch(() => messages.value.map((m) => m.content).join("|"), () => { saveToStorage(); });

const sendMessage = async () => {
  if (!input.value.trim() || loading.value) return;
  const userMessage: Message = { id: generateId(), role: "user", content: input.value, timestamp: new Date() };
  messages.value.push(userMessage);
  input.value = "";
  const assistantMessage: Message = { id: generateId(), role: "assistant", content: "", reasoning: "", timestamp: new Date() };
  messages.value.push(assistantMessage);
  loading.value = true;
  await scrollToBottom();

  try {
    const apiMessages = messages.value.filter((m) => m.id !== assistantMessage.id).map((m) => ({ role: m.role, content: m.content }));
    await chatCompletionStream(
      { model: "mimo-v2.6-pro", messages: apiMessages, max_tokens: 2048, temperature: 0.7 },
      (chunk) => { assistantMessage.content += chunk; scrollToBottom(); },
      (reasoning) => { assistantMessage.reasoning = (assistantMessage.reasoning || "") + reasoning; scrollToBottom(); }
    );
  } catch (error: any) {
    assistantMessage.content = `错误: ${error.message}`;
  } finally {
    loading.value = false;
  }
};

const clearChat = () => {
  messages.value = [];
  const conv = conversations.value.find((c) => c.id === currentConversationId.value);
  if (conv) { conv.messages = []; conv.title = "新对话"; conv.updatedAt = now(); }
  saveToStorage();
};

const copyMessage = async (msg: Message) => {
  try { await navigator.clipboard.writeText(msg.content); copied.value = msg.id; setTimeout(() => (copied.value = null), 2000); } catch {}
};

const handleKeydown = (e: KeyboardEvent) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); } };
</script>

<template>
  <div class="h-full flex flex-col relative">
    <header class="p-4 border-b border-white/10 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center">
          <Sparkles class="w-6 h-6 text-white" />
        </div>
        <div>
          <h1 class="text-lg font-bold text-white">文字对话</h1>
          <p class="text-xs text-gray-400">{{ activeModel }} · 连续对话已开启</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <label class="flex items-center gap-1.5 px-3 py-2 text-sm text-gray-400 hover:text-white cursor-pointer select-none rounded-lg hover:bg-white/5 transition-all">
          <input type="checkbox" v-model="showReasoning" class="w-3.5 h-3.5 rounded accent-purple-500" />
          <span class="text-xs">显示思考</span>
        </label>
        <button @click="showHistory = !showHistory" class="flex items-center gap-2 px-4 py-2 text-sm text-gray-400 hover:text-white hover:bg-white/5 rounded-lg transition-all">
          <Clock class="w-4 h-4" /> 历史
        </button>
        <button @click="newConversation" class="flex items-center gap-2 px-4 py-2 text-sm text-gray-400 hover:text-white hover:bg-white/5 rounded-lg transition-all">
          <Plus class="w-4 h-4" /> 新对话
        </button>
        <button @click="clearChat" class="flex items-center gap-2 px-4 py-2 text-sm text-gray-400 hover:text-white hover:bg-white/5 rounded-lg transition-all">
          <RotateCcw class="w-4 h-4" /> 清空
        </button>
      </div>
    </header>

    <div class="flex-1 flex overflow-hidden">
      <div id="chat-messages" class="flex-1 overflow-y-auto p-4 space-y-4">
        <div v-if="messages.length === 0" class="flex flex-col items-center justify-center h-full text-center">
          <div class="w-20 h-20 rounded-2xl bg-gradient-to-br from-purple-500/20 to-indigo-600/20 flex items-center justify-center mb-4 animate-float">
            <Sparkles class="w-10 h-10 text-purple-400" />
          </div>
          <h2 class="text-xl font-bold text-white mb-2">MiMo-V2.6-Pro</h2>
          <p class="text-gray-400 max-w-md">旗舰推理模型，1.02T总参数/42B激活参数，1M超长上下文。支持连续对话记忆。</p>
          <div class="mt-6 grid grid-cols-2 gap-3 max-w-md">
            <button v-for="prompt in ['帮我写一个Python脚本', '解释量子计算原理', '分析这段代码的性能', '规划一个项目架构']" :key="prompt" @click="input = prompt" class="p-3 text-sm text-left text-gray-300 bg-white/5 rounded-xl hover:bg-white/10 border border-white/5 hover:border-purple-500/30 transition-all">
              {{ prompt }}
            </button>
          </div>
        </div>

        <div v-for="msg in messages" :key="msg.id" class="flex gap-3" :class="msg.role === 'user' ? 'justify-end' : 'justify-start'">
          <div class="max-w-[80%] rounded-2xl p-4" :class="[msg.role === 'user' ? 'bg-purple-600 text-white' : 'glass text-white']">
            <div v-if="msg.reasoning && showReasoning" class="mb-3 p-3 bg-black/20 rounded-xl text-sm">
              <div class="text-xs text-purple-400 mb-2 font-medium">思考过程</div>
              <div class="text-gray-300 whitespace-pre-wrap">{{ msg.reasoning }}</div>
            </div>
            <div v-if="msg.role === 'user'" class="whitespace-pre-wrap">{{ msg.content }}</div>
            <div v-else class="markdown-body" v-html="renderMarkdown(msg.content)"></div>
            <div v-if="msg.role === 'assistant' && msg.content" class="mt-3 flex items-center gap-2">
              <button @click="copyMessage(msg)" class="flex items-center gap-1 text-xs text-gray-400 hover:text-white transition-all">
                <Check v-if="copied === msg.id" class="w-3 h-3 text-green-400" />
                <Copy v-else class="w-3 h-3" /> {{ copied === msg.id ? "已复制" : "复制" }}
              </button>
            </div>
          </div>
        </div>

        <div v-if="loading && !messages[messages.length - 1]?.content" class="flex justify-start">
          <div class="glass rounded-2xl p-4"><Loader2 class="w-5 h-5 text-purple-400 animate-spin" /></div>
        </div>
      </div>

      <!-- History Panel -->
      <Transition name="slide">
        <div v-if="showHistory" class="w-72 border-l border-white/10 bg-black/30 flex flex-col overflow-hidden">
          <div class="p-3 border-b border-white/10 flex items-center justify-between">
            <span class="text-sm font-medium text-white">对话历史</span>
            <button @click="showHistory = false" class="p-1 text-gray-400 hover:text-white transition-colors">
              <X class="w-4 h-4" />
            </button>
          </div>
          <div class="flex-1 overflow-y-auto p-2 space-y-1">
            <div v-if="conversations.length === 0" class="p-4 text-center text-gray-500 text-sm">暂无历史对话</div>
            <button
              v-for="conv in conversations"
              :key="conv.id"
              @click="loadConversation(conv)"
              class="w-full text-left p-3 rounded-xl transition-all group"
              :class="currentConversationId === conv.id ? 'bg-purple-500/20 border border-purple-500/30' : 'hover:bg-white/5 border border-transparent'"
            >
              <div class="text-sm text-white truncate">{{ conv.title }}</div>
              <div class="flex items-center justify-between mt-1">
                <span class="text-xs text-gray-500">{{ formatDate(conv.updatedAt) }}</span>
                <button @click.stop="deleteConversation(conv.id)" class="p-1 text-gray-600 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-all">
                  <Trash2 class="w-3 h-3" />
                </button>
              </div>
            </button>
          </div>
        </div>
      </Transition>
    </div>

    <div class="p-4 border-t border-white/10">
      <div class="flex gap-3">
        <textarea v-model="input" @keydown="handleKeydown" placeholder="输入消息... (Enter 发送，Shift+Enter 换行)" rows="1" class="flex-1 px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500 resize-none transition-all" />
        <button @click="sendMessage" :disabled="!input.trim() || loading" class="px-4 py-3 bg-purple-600 hover:bg-purple-700 text-white rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed hover:shadow-lg hover:shadow-purple-500/25">
          <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
          <Send v-else class="w-5 h-5" />
        </button>
      </div>
    </div>

    <!-- 图片大图预览遮罩 -->
    <Transition name="fade">
      <div v-if="previewImage" class="fixed inset-0 z-[100] flex items-center justify-center bg-black/80 backdrop-blur-sm cursor-pointer" @click="closePreview">
        <button class="absolute top-4 right-4 p-2 bg-white/10 hover:bg-white/20 rounded-full transition-all" @click="closePreview">
          <X class="w-6 h-6 text-white" />
        </button>
        <img :src="previewImage" class="max-w-[90vw] max-h-[90vh] object-contain rounded-lg shadow-2xl" @click.stop />
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.slide-enter-active, .slide-leave-active { transition: all 0.3s ease; }
.slide-enter-from, .slide-leave-to { transform: translateX(100%); opacity: 0; }
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
