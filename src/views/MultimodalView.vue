<script setup lang="ts">
import { ref, computed, nextTick, watch, onMounted } from "vue";
import { Send, Loader2, Image, RotateCcw, Upload, X, FileText, Clock, Plus, Trash2 } from "lucide-vue-next";
import { marked } from "marked";
import { chatCompletionStream, resolveModel } from "../api/client";

const activeModel = computed(() =>
  resolveModel("mimo-v2.6-pro", [
    "mimo-v2.6-pro",
    "mimo-v2.6-flash",
    "mimo-v2.6-pro-ultraspeed",
  ])
);

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  images?: string[];
  files?: { name: string; content: string }[];
  timestamp: Date;
}

interface Conversation {
  id: string;
  title: string;
  messages: Message[];
  createdAt: string;
  updatedAt: string;
}

// 配置marked：启用换行符解析
marked.setOptions({ breaks: true, gfm: true });

const HISTORY_KEY = "mimo_multimodal_conversations";
const CURRENT_KEY = "mimo_multimodal_current_id";
const conversations = ref<Conversation[]>([]);
const currentConversationId = ref("");
const messages = ref<Message[]>([]);
const input = ref("");
const loading = ref(false);
const uploadedImages = ref<{ name: string; data: string }[]>([]);
const uploadedFiles = ref<{ name: string; content: string }[]>([]);
const dragOver = ref(false);
const dragCounter = ref(0);
const showHistory = ref(false);
const previewImage = ref<string | null>(null);
const unsupportedFileMsg = ref<string | null>(null);

// 支持的文件格式
const SUPPORTED_IMAGE_EXTS = [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"];
const SUPPORTED_AUDIO_EXTS = [".wav", ".mp3", ".aac", ".flac", ".ogg", ".m4a"];
const SUPPORTED_VIDEO_EXTS = [".mp4", ".avi", ".mov", ".mkv", ".webm"];
const SUPPORTED_TEXT_EXTS = [".txt", ".md", ".json", ".csv", ".py", ".js", ".ts", ".html", ".css", ".xml", ".yaml", ".yml", ".log", ".sh", ".bat", ".sql"];
const SUPPORTED_EXTS = [...SUPPORTED_IMAGE_EXTS, ...SUPPORTED_AUDIO_EXTS, ...SUPPORTED_VIDEO_EXTS, ...SUPPORTED_TEXT_EXTS, ".pdf"];

const getFileExt = (name: string) => {
  const idx = name.lastIndexOf(".");
  return idx >= 0 ? name.substring(idx).toLowerCase() : "";
};

const isFileSupported = (file: File): boolean => {
  const ext = getFileExt(file.name);
  if (file.type.startsWith("image/") || file.type.startsWith("audio/") || file.type.startsWith("video/")) return true;
  return SUPPORTED_EXTS.includes(ext);
};

const showUnsupportedWarning = (names: string[]) => {
  unsupportedFileMsg.value = `不支持的文件格式: ${names.join(", ")}。支持的格式: 图片(${SUPPORTED_IMAGE_EXTS.join("/")})，音频(${SUPPORTED_AUDIO_EXTS.join("/")})，视频(${SUPPORTED_VIDEO_EXTS.join("/")})，文本(${SUPPORTED_TEXT_EXTS.join("/")})`;
  setTimeout(() => { unsupportedFileMsg.value = null; }, 5000);
};

const handleDragEnter = (e: DragEvent) => {
  e.preventDefault();
  dragCounter.value++;
  if (e.dataTransfer?.types.includes("Files")) dragOver.value = true;
};

const handleDragLeave = (e: DragEvent) => {
  e.preventDefault();
  dragCounter.value--;
  if (dragCounter.value <= 0) { dragCounter.value = 0; dragOver.value = false; }
};

const handleDragOver = (e: DragEvent) => { e.preventDefault(); };

const scrollToBottom = async () => {
  await nextTick();
  const container = document.getElementById("multimodal-messages");
  if (container) container.scrollTop = container.scrollHeight;
};

const generateId = () => Math.random().toString(36).substr(2, 9);
const now = () => new Date().toISOString();

// 渲染markdown内容
const renderMarkdown = (text: string): string => {
  try { return marked.parse(text) as string; } catch { return text; }
};

// 历史对话管理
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
    if (conversations.value.length > 0) loadConversation(conversations.value[0]);
    else newConversation();
  }
  localStorage.setItem(HISTORY_KEY, JSON.stringify(conversations.value));
};

const formatDate = (iso: string) => {
  const d = new Date(iso);
  return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours().toString().padStart(2, "0")}:${d.getMinutes().toString().padStart(2, "0")}`;
};

// 图片大图预览
const openPreview = (src: string) => { previewImage.value = src; };
const closePreview = () => { previewImage.value = null; };

onMounted(() => {
  loadFromStorage();
  if (!currentConversationId.value) newConversation();
});

watch(() => messages.value.length, () => { saveToStorage(); });
watch(() => messages.value.map((m) => m.content).join("|"), () => { saveToStorage(); });

const handleImageUpload = (e: Event) => {
  const files = (e.target as HTMLInputElement).files;
  if (!files) return;
  for (const file of files) {
    if (file.type.startsWith("image/")) {
      const reader = new FileReader();
      reader.onload = (ev) => {
        uploadedImages.value.push({ name: file.name, data: ev.target?.result as string });
      };
      reader.readAsDataURL(file);
    }
  }
};

// 读取文件内容（支持文本、PDF、音频、视频等文件）
const readFileContent = async (file: File): Promise<string> => {
  // 纯文本类型直接读取
  if (file.type.startsWith("text/") || /\.(txt|md|json|csv|py|js|ts|html|css|xml|yaml|yml|log|sh|bat|sql|java|c|cpp|h|go|rs|rb|php)$/i.test(file.name)) {
    return await file.text();
  }
  // PDF文件提示暂不支持
  if (file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf")) {
    return `[PDF文件: ${file.name}，暂不支持PDF文本提取。如需分析PDF内容，请先复制文本后粘贴发送。]`;
  }
  // 音频和视频文件读取为data URL
  if (file.type.startsWith("audio/") || file.type.startsWith("video/")) {
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = (ev) => resolve(ev.target?.result as string);
      reader.onerror = () => resolve(`[无法读取文件: ${file.name}]`);
      reader.readAsDataURL(file);
    });
  }
  // 其他文件尝试读取为文本
  try {
    const text = await file.text();
    // 检查是否为乱码（包含大量不可打印字符）
    const printable = text.replace(/[\x00-\x08\x0E-\x1F]/g, "").length;
    if (printable < text.length * 0.5) {
      return `[二进制文件: ${file.name}，暂不支持此格式的内容提取。]`;
    }
    return text;
  } catch {
    return `[无法读取文件: ${file.name}]`;
  }
};

const handleDrop = async (e: DragEvent) => {
  e.preventDefault();
  dragOver.value = false;
  dragCounter.value = 0;
  const files = e.dataTransfer?.files;
  if (!files) return;
  const unsupported: string[] = [];
  for (const file of files) {
    if (!isFileSupported(file)) {
      unsupported.push(file.name);
      continue;
    }
    if (file.type.startsWith("image/")) {
      const reader = new FileReader();
      reader.onload = (ev) => {
        uploadedImages.value.push({ name: file.name, data: ev.target?.result as string });
      };
      reader.readAsDataURL(file);
    } else if (file.type.startsWith("audio/") || file.type.startsWith("video/")) {
      const reader = new FileReader();
      reader.onload = (ev) => {
        uploadedFiles.value.push({ name: file.name, content: ev.target?.result as string });
      };
      reader.readAsDataURL(file);
    } else {
      const content = await readFileContent(file);
      uploadedFiles.value.push({ name: file.name, content });
    }
  }
  if (unsupported.length > 0) showUnsupportedWarning(unsupported);
};

const handleFileUpload = async (e: Event) => {
  const files = (e.target as HTMLInputElement).files;
  if (!files) return;
  const unsupported: string[] = [];
  for (const file of files) {
    if (!isFileSupported(file)) {
      unsupported.push(file.name);
      continue;
    }
    if (file.type.startsWith("audio/") || file.type.startsWith("video/")) {
      const reader = new FileReader();
      reader.onload = (ev) => {
        uploadedFiles.value.push({ name: file.name, content: ev.target?.result as string });
      };
      reader.readAsDataURL(file);
    } else {
      const content = await readFileContent(file);
      uploadedFiles.value.push({ name: file.name, content });
    }
  }
  if (unsupported.length > 0) showUnsupportedWarning(unsupported);
};

const removeImage = (index: number) => { uploadedImages.value.splice(index, 1); };
const removeFile = (index: number) => { uploadedFiles.value.splice(index, 1); };

const sendMessage = async () => {
  if (!input.value.trim() || loading.value) return;

  // 保存当前上传的图片和文件引用
  const currentImages = [...uploadedImages.value];
  const currentFiles = [...uploadedFiles.value];
  const currentInput = input.value;

  // 构建用户消息（保存图片和文件信息，用于历史记录和API重建）
  const userMessage: Message = {
    id: generateId(),
    role: "user",
    content: currentInput,
    images: currentImages.map((img) => img.data),
    files: currentFiles.length > 0 ? currentFiles : undefined,
    timestamp: new Date(),
  };
  messages.value.push(userMessage);

  // 清空输入和上传区
  input.value = "";
  uploadedImages.value = [];
  uploadedFiles.value = [];

  const assistantMessage: Message = { id: generateId(), role: "assistant", content: "", timestamp: new Date() };
  messages.value.push(assistantMessage);
  loading.value = true;
  await scrollToBottom();

  try {
    // 构建API消息列表，正确处理多模态内容
    const apiMessages = messages.value.filter((m) => m.id !== assistantMessage.id).map((m) => {
      if (m.role === "user" && ((m.images && m.images.length > 0) || (m.files && m.files.length > 0))) {
        const msgContent: any[] = [];
        // 添加图片
        if (m.images) {
          for (const img of m.images) {
            msgContent.push({ type: "image_url", image_url: { url: img } });
          }
        }
        // 构建文本内容（包含文件内容）
        let textContent = m.content;
        if (m.files && m.files.length > 0) {
          const fileContents = m.files.map((f) => `--- ${f.name} ---\n${f.content}`).join("\n\n");
          textContent = `上传的文件内容:\n${fileContents}\n\n用户问题: ${m.content}`;
        }
        msgContent.push({ type: "text", text: textContent });
        return { role: m.role, content: msgContent };
      }
      return { role: m.role, content: m.content };
    });

    await chatCompletionStream({ model: "mimo-v2.6-pro", messages: apiMessages, max_tokens: 2048, temperature: 0.7 }, (chunk) => { assistantMessage.content += chunk; scrollToBottom(); });
  } catch (error: any) {
    assistantMessage.content = `错误: ${error.message}`;
  } finally {
    loading.value = false;
  }
};

const clearChat = () => {
  messages.value = [];
  uploadedImages.value = [];
  uploadedFiles.value = [];
  const conv = conversations.value.find((c) => c.id === currentConversationId.value);
  if (conv) { conv.messages = []; conv.title = "新对话"; conv.updatedAt = now(); }
  saveToStorage();
};
const handleKeydown = (e: KeyboardEvent) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(); } };
</script>

<template>
  <div class="h-full flex flex-col relative"
    @dragenter="handleDragEnter"
    @dragover="handleDragOver"
    @dragleave="handleDragLeave"
    @drop="handleDrop"
  >
    <header class="p-4 border-b border-white/10 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-cyan-600 flex items-center justify-center">
          <Image class="w-6 h-6 text-white" />
        </div>
        <div>
          <h1 class="text-lg font-bold text-white">多模态对话</h1>
          <div class="text-xs text-gray-400 space-y-0.5">
            <p>{{ activeModel }}</p>
            <p>图片(jpg/png/gif/webp/bmp) · 音频(wav/mp3/aac/flac)</p>
            <p>视频(mp4/avi/mov/mkv) · 文本(txt/md/json/csv/py/js...)</p>
          </div>
        </div>
      </div>
      <div class="flex items-center gap-2">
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

    <!-- 不支持文件格式提示 -->
    <Transition name="fade">
      <div v-if="unsupportedFileMsg" class="mx-4 mt-2 px-4 py-3 bg-red-500/20 border border-red-500/30 rounded-xl text-sm text-red-300 flex items-start gap-2">
        <X class="w-4 h-4 flex-shrink-0 mt-0.5 cursor-pointer hover:text-red-200" @click="unsupportedFileMsg = null" />
        <span>{{ unsupportedFileMsg }}</span>
      </div>
    </Transition>

    <div class="flex-1 flex overflow-hidden">
      <div
        id="multimodal-messages"
        class="flex-1 overflow-y-auto p-4 space-y-4 relative"
      >
        <div
          v-if="dragOver"
          class="absolute inset-0 z-50 flex items-center justify-center bg-blue-500/10 border-2 border-dashed border-blue-500 rounded-2xl m-4 pointer-events-none"
        >
          <div class="text-center">
            <Upload class="w-12 h-12 text-blue-400 mx-auto mb-3" />
            <p class="text-lg font-semibold text-white">释放文件以上传</p>
            <p class="text-sm text-gray-400">支持图片、音频、视频和文本文件</p>
          </div>
        </div>
        <div v-if="messages.length === 0" class="flex flex-col items-center justify-center h-full text-center">
          <div class="w-20 h-20 rounded-2xl bg-gradient-to-br from-blue-500/20 to-cyan-600/20 flex items-center justify-center mb-4 animate-float">
            <Image class="w-10 h-10 text-blue-400" />
          </div>
          <h2 class="text-xl font-bold text-white mb-2">MiMo-V2.6-Pro 全模态</h2>
          <p class="text-gray-400 max-w-md">支持图像、视频、音频、文本的原生理解，1M上下文。</p>
          <p class="text-gray-500 text-sm mt-3">拖拽文件到此处快速上传</p>
        </div>

        <div v-for="msg in messages" :key="msg.id" class="flex gap-3" :class="msg.role === 'user' ? 'justify-end' : 'justify-start'">
          <div class="max-w-[80%] rounded-2xl p-4" :class="[msg.role === 'user' ? 'bg-blue-600 text-white' : 'glass text-white']">
            <div v-if="msg.images && msg.images.length > 0" class="mb-3 flex flex-wrap gap-2">
              <img v-for="(img, i) in msg.images" :key="i" :src="img" class="max-w-[200px] max-h-[200px] rounded-lg object-cover cursor-pointer hover:opacity-80 transition-opacity" @click="openPreview(img)" />
            </div>
            <!-- 用户消息：纯文本 -->
            <div v-if="msg.role === 'user'" class="whitespace-pre-wrap">{{ msg.content }}</div>
            <!-- AI消息：Markdown渲染 -->
            <div v-else class="markdown-body" v-html="renderMarkdown(msg.content)"></div>
          </div>
        </div>

        <div v-if="loading && !messages[messages.length - 1]?.content" class="flex justify-start">
          <div class="glass rounded-2xl p-4"><Loader2 class="w-5 h-5 text-blue-400 animate-spin" /></div>
        </div>
      </div>

      <!-- History Panel -->
      <Transition name="slide">
        <div v-if="showHistory" class="w-72 border-l border-white/10 bg-black/30 flex flex-col overflow-hidden">
          <div class="p-3 border-b border-white/10 flex items-center justify-between">
            <span class="text-sm font-medium text-white">历史任务</span>
            <button @click="showHistory = false" class="p-1 text-gray-400 hover:text-white transition-colors">
              <X class="w-4 h-4" />
            </button>
          </div>
          <div class="flex-1 overflow-y-auto p-2 space-y-1">
            <div v-if="conversations.length === 0" class="p-4 text-center text-gray-500 text-sm">暂无历史记录</div>
            <button
              v-for="conv in conversations"
              :key="conv.id"
              @click="loadConversation(conv)"
              class="w-full text-left p-3 rounded-xl transition-all group"
              :class="currentConversationId === conv.id ? 'bg-blue-500/20 border border-blue-500/30' : 'hover:bg-white/5 border border-transparent'"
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

    <div v-if="uploadedImages.length > 0 || uploadedFiles.length > 0" class="px-4 py-2 border-t border-white/10">
      <div class="flex flex-wrap gap-2">
        <div v-for="(img, i) in uploadedImages" :key="'img-' + i" class="relative group">
          <img :src="img.data" class="w-16 h-16 rounded-lg object-cover" />
          <button @click="removeImage(i)" class="absolute -top-1 -right-1 w-5 h-5 bg-red-500 rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
            <X class="w-3 h-3 text-white" />
          </button>
        </div>
        <div v-for="(file, i) in uploadedFiles" :key="'file-' + i" class="relative group">
          <div class="w-16 h-16 rounded-lg bg-white/5 flex flex-col items-center justify-center p-1">
            <FileText class="w-6 h-6 text-blue-400" />
            <span class="text-[10px] text-gray-400 truncate w-full text-center">{{ file.name }}</span>
          </div>
          <button @click="removeFile(i)" class="absolute -top-1 -right-1 w-5 h-5 bg-red-500 rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
            <X class="w-3 h-3 text-white" />
          </button>
        </div>
      </div>
    </div>

    <div class="p-4 border-t border-white/10">
      <div class="flex gap-3">
        <div class="flex gap-1">
          <label class="px-3 py-3 bg-white/5 hover:bg-white/10 text-gray-400 hover:text-white rounded-xl cursor-pointer transition-all border border-white/10">
            <Upload class="w-5 h-5" />
            <input type="file" accept="image/*" multiple class="hidden" @change="handleImageUpload" />
          </label>
          <label class="px-3 py-3 bg-white/5 hover:bg-white/10 text-gray-400 hover:text-white rounded-xl cursor-pointer transition-all border border-white/10">
            <FileText class="w-5 h-5" />
            <input type="file" accept=".txt,.md,.json,.csv,.py,.js,.ts,.html,.css,.xml,.yaml,.yml,.log,.sh,.bat,.sql,.pdf,audio/*,video/*" multiple class="hidden" @change="handleFileUpload" />
          </label>
        </div>
        <textarea v-model="input" @keydown="handleKeydown" placeholder="输入消息或上传图片/文件..." rows="1" class="flex-1 px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none transition-all" />
        <button @click="sendMessage" :disabled="!input.trim() || loading" class="px-4 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed hover:shadow-lg hover:shadow-blue-500/25">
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
