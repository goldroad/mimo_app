<script setup lang="ts">
import { ref, onMounted } from "vue";
import { Mic, Upload, Loader2, Copy, Check, FileAudio, Clock, Trash2, X } from "lucide-vue-next";
import { speechRecognition } from "../api/client";

interface TaskRecord {
  id: string;
  fileName: string;
  result: string;
  timestamp: string;
}

const HISTORY_KEY = "mimo_asr_history";
const audioFile = ref<File | null>(null);
const audioPreview = ref("");
const loading = ref(false);
const result = ref("");
const copied = ref(false);
const dragOver = ref(false);
const dragCounter = ref(0);
const showHistory = ref(false);
const taskHistory = ref<TaskRecord[]>([]);

const loadHistory = () => {
  try { const saved = localStorage.getItem(HISTORY_KEY); if (saved) taskHistory.value = JSON.parse(saved); } catch {}
};
const saveHistory = () => { localStorage.setItem(HISTORY_KEY, JSON.stringify(taskHistory.value)); };
onMounted(() => { loadHistory(); });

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

const handleDrop = (e: DragEvent) => {
  e.preventDefault();
  dragOver.value = false;
  dragCounter.value = 0;
  const files = e.dataTransfer?.files;
  if (files && files.length > 0 && files[0].type.startsWith("audio/")) setAudioFile(files[0]);
};

const handleFileSelect = (e: Event) => {
  const files = (e.target as HTMLInputElement).files;
  if (files && files.length > 0) setAudioFile(files[0]);
};

const setAudioFile = (file: File) => {
  audioFile.value = file;
  audioPreview.value = URL.createObjectURL(file);
  result.value = "";
};

const clearAudio = () => {
  if (audioPreview.value) URL.revokeObjectURL(audioPreview.value);
  audioFile.value = null;
  audioPreview.value = "";
  result.value = "";
};

const transcribe = async () => {
  if (!audioFile.value) return;
  loading.value = true;
  result.value = "";
  try {
    const reader = new FileReader();
    const base64 = await new Promise<string>((resolve) => {
      reader.onload = (e) => resolve((e.target?.result as string).split(",")[1]);
      reader.readAsDataURL(audioFile.value!);
    });
    
    const format = audioFile.value.name.split(".").pop()?.toLowerCase() || "wav";
    const recognizedText = await speechRecognition(base64, format);
    result.value = recognizedText;
    // 保存到历史
    taskHistory.value.unshift({ id: Math.random().toString(36).substr(2, 9), fileName: audioFile.value.name, result: recognizedText, timestamp: new Date().toISOString() });
    if (taskHistory.value.length > 50) taskHistory.value.pop();
    saveHistory();
  } catch (error: any) {
    result.value = `识别失败: ${error.message}`;
  } finally {
    loading.value = false;
  }
};

const copyResult = async () => {
  try { await navigator.clipboard.writeText(result.value); copied.value = true; setTimeout(() => (copied.value = false), 2000); } catch {}
};

const formatDate = (iso: string) => {
  const d = new Date(iso);
  return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours().toString().padStart(2, "0")}:${d.getMinutes().toString().padStart(2, "0")}`;
};
const loadHistoryItem = (item: TaskRecord) => { result.value = item.result; showHistory.value = false; };
const deleteHistory = (id: string) => { taskHistory.value = taskHistory.value.filter((t) => t.id !== id); saveHistory(); };

const formatFileSize = (bytes: number) => {
  if (bytes < 1024) return bytes + " B";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + " KB";
  return (bytes / (1024 * 1024)).toFixed(2) + " MB";
};
</script>

<template>
  <div
    class="h-full flex flex-col"
    @dragenter="handleDragEnter"
    @dragover="handleDragOver"
    @dragleave="handleDragLeave"
    @drop="handleDrop"
  >
    <header class="p-4 border-b border-white/10 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-green-500 to-emerald-600 flex items-center justify-center">
          <Mic class="w-6 h-6 text-white" />
        </div>
        <div>
          <h1 class="text-lg font-bold text-white">音频识别</h1>
          <p class="text-xs text-gray-400">mimo-v2.5-asr · 中英双语+方言+歌词</p>
        </div>
      </div>
      <button @click="showHistory = !showHistory" class="flex items-center gap-2 px-4 py-2 text-sm text-gray-400 hover:text-white hover:bg-white/5 rounded-lg transition-all">
        <Clock class="w-4 h-4" /> 历史任务
      </button>
    </header>

    <div class="flex-1 flex overflow-hidden">
      <div class="flex-1 overflow-y-auto p-6 relative">
      <div
        v-if="dragOver"
        class="absolute inset-0 z-50 flex items-center justify-center bg-green-500/10 border-2 border-dashed border-green-500 rounded-2xl m-4 pointer-events-none"
      >
        <div class="text-center">
          <FileAudio class="w-12 h-12 text-green-400 mx-auto mb-3" />
          <p class="text-lg font-semibold text-white">释放音频文件以上传</p>
          <p class="text-sm text-gray-400">支持 WAV、MP3 等音频格式</p>
        </div>
      </div>
      <div class="max-w-2xl mx-auto space-y-6">
        <div class="glass rounded-2xl p-8 text-center transition-all duration-200" :class="dragOver ? 'border-green-500 bg-green-500/10' : ''">
          <div v-if="!audioFile">
            <div class="w-16 h-16 rounded-2xl bg-gradient-to-br from-green-500/20 to-emerald-600/20 flex items-center justify-center mx-auto mb-4">
              <FileAudio class="w-8 h-8 text-green-400" />
            </div>
            <h3 class="text-lg font-semibold text-white mb-2">上传音频文件</h3>
            <p class="text-sm text-gray-400 mb-4">拖拽音频文件到此处，或点击选择文件</p>
            <label class="inline-flex items-center gap-2 px-6 py-3 bg-green-600 hover:bg-green-700 text-white rounded-xl cursor-pointer transition-all">
              <Upload class="w-4 h-4" /> 选择音频
              <input type="file" accept="audio/*" class="hidden" @change="handleFileSelect" />
            </label>
          </div>
          <div v-else class="space-y-4">
            <audio :src="audioPreview" controls class="w-full max-w-md mx-auto" />
            <div class="flex items-center justify-center gap-4">
              <div class="text-sm text-gray-400">
                <span class="text-white font-medium">{{ audioFile.name }}</span>
                <span class="mx-2">·</span>{{ formatFileSize(audioFile.size) }}
              </div>
              <button @click="clearAudio" class="text-sm text-red-400 hover:text-red-300 transition-colors">移除</button>
            </div>
            <p class="text-xs text-gray-500">拖拽新音频文件可替换</p>
          </div>
        </div>

        <button v-if="audioFile" @click="transcribe" :disabled="loading" class="w-full flex items-center justify-center gap-2 px-6 py-4 bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-700 hover:to-emerald-700 text-white rounded-xl transition-all disabled:opacity-50 shadow-lg shadow-green-500/25">
          <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
          <Mic v-else class="w-5 h-5" /> {{ loading ? "识别中..." : "开始识别" }}
        </button>

        <div v-if="result" class="glass rounded-2xl p-6">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold text-white">识别结果</h3>
            <button @click="copyResult" class="flex items-center gap-1 text-sm text-gray-400 hover:text-white transition-all">
              <Check v-if="copied" class="w-4 h-4 text-green-400" />
              <Copy v-else class="w-4 h-4" /> {{ copied ? "已复制" : "复制" }}
            </button>
          </div>
          <div class="p-4 bg-black/20 rounded-xl text-gray-300 whitespace-pre-wrap">{{ result }}</div>
        </div>

        <div class="glass rounded-2xl p-6">
          <h3 class="text-lg font-semibold text-white mb-4">功能特点</h3>
          <div class="grid grid-cols-2 gap-3">
            <div v-for="feature in [{ title: '中英双语', desc: '准确识别中文和英文' }, { title: '方言识别', desc: '支持多种中国方言' }, { title: '歌词转写', desc: '识别歌曲中的歌词' }, { title: '噪声鲁棒', desc: '复杂环境也能识别' }]" :key="feature.title" class="p-3 bg-white/5 rounded-xl">
              <div class="font-medium text-white text-sm">{{ feature.title }}</div>
              <div class="text-xs text-gray-400 mt-1">{{ feature.desc }}</div>
            </div>
          </div>
        </div>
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
            <div v-if="taskHistory.length === 0" class="p-4 text-center text-gray-500 text-sm">暂无历史记录</div>
            <button
              v-for="item in taskHistory"
              :key="item.id"
              @click="loadHistoryItem(item)"
              class="w-full text-left p-3 rounded-xl transition-all group hover:bg-white/5 border border-transparent"
            >
              <div class="text-sm text-white truncate">{{ item.fileName }}</div>
              <div class="text-xs text-gray-400 truncate mt-1">{{ item.result.substring(0, 50) }}...</div>
              <div class="flex items-center justify-between mt-1">
                <span class="text-xs text-gray-500">{{ formatDate(item.timestamp) }}</span>
                <button @click.stop="deleteHistory(item.id)" class="p-1 text-gray-600 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-all">
                  <Trash2 class="w-3 h-3" />
                </button>
              </div>
            </button>
          </div>
        </div>
      </Transition>
    </div>
  </div>
</template>

<style scoped>
.slide-enter-active, .slide-leave-active { transition: all 0.3s ease; }
.slide-enter-from, .slide-leave-to { transform: translateX(100%); opacity: 0; }
</style>