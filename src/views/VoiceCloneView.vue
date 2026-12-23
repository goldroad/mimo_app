<script setup lang="ts">
import { ref, onMounted } from "vue";
import { UserCheck, Loader2, Upload, Download, Play, Pause, X, Mic, Clock, Trash2 } from "lucide-vue-next";
import { voiceClone } from "../api/client";

interface TaskRecord {
  id: string;
  text: string;
  fileName: string;
  format: string;
  timestamp: string;
}

const HISTORY_KEY = "mimo_voiceclone_history";
const text = ref("你好，这是音色克隆演示。我的声音可以被完美复制，听起来就像原声一样自然。");
const audioFile = ref<File | null>(null);
const audioPreview = ref("");
const format = ref<"wav" | "mp3">("wav");
const inputFormat = ref("wav");
const loading = ref(false);
const resultUrl = ref("");
const isPlaying = ref(false);
const audioElement = ref<HTMLAudioElement | null>(null);
const dragOver = ref(false);
const dragCounter = ref(0);
const showHistory = ref(false);
const taskHistory = ref<TaskRecord[]>([]);

const loadHistory = () => { try { const saved = localStorage.getItem(HISTORY_KEY); if (saved) taskHistory.value = JSON.parse(saved); } catch {} };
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
  // 官方限制 Base64 后不超过 10 MB，原始文件按 4/3 膨胀预估约 7.5 MB
  if (file.size > 7.5 * 1024 * 1024) {
    alert("参考音频过大：官方限制 Base64 后不超过 10MB，请缩短或压缩音频（原始文件建议 ≤7.5MB）");
    return;
  }
  if (audioPreview.value) URL.revokeObjectURL(audioPreview.value);
  audioFile.value = file;
  audioPreview.value = URL.createObjectURL(file);
  resultUrl.value = "";
  // 自动检测文件格式
  const ext = file.name.split(".").pop()?.toLowerCase() || "wav";
  inputFormat.value = ext;
  console.log(`[VoiceClone] 检测到输入格式: ${ext}`);
};

/**
 * 将音频文件转换为 WAV 格式
 * 使用 Web Audio API 解码，然后编码为 WAV
 */
async function convertToWav(file: File): Promise<{ base64: string; blob: Blob }> {
  const arrayBuffer = await file.arrayBuffer();
  const audioContext = new AudioContext();
  try {
    const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
    const wavBlob = audioBufferToWav(audioBuffer);
    const wavBase64 = await blobToBase64(wavBlob);
    return { base64: wavBase64, blob: wavBlob };
  } finally {
    audioContext.close();
  }
}

/**
 * 将 AudioBuffer 编码为 WAV Blob
 */
function audioBufferToWav(buffer: AudioBuffer): Blob {
  const numChannels = buffer.numberOfChannels;
  const sampleRate = buffer.sampleRate;
  const format = 1; // PCM
  const bitDepth = 16;
  const bytesPerSample = bitDepth / 8;
  const blockAlign = numChannels * bytesPerSample;
  const dataSize = buffer.length * blockAlign;
  const bufferSize = 44 + dataSize;
  const arrayBuffer = new ArrayBuffer(bufferSize);
  const view = new DataView(arrayBuffer);

  // WAV 文件头
  writeString(view, 0, "RIFF");
  view.setUint32(4, bufferSize - 8, true);
  writeString(view, 8, "WAVE");
  writeString(view, 12, "fmt ");
  view.setUint32(16, 16, true); // fmt chunk size
  view.setUint16(20, format, true);
  view.setUint16(22, numChannels, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * blockAlign, true); // byte rate
  view.setUint16(32, blockAlign, true);
  view.setUint16(34, bitDepth, true);
  writeString(view, 36, "data");
  view.setUint32(40, dataSize, true);

  // 写入音频数据
  const channels: Float32Array[] = [];
  for (let i = 0; i < numChannels; i++) {
    channels.push(buffer.getChannelData(i));
  }
  let offset = 44;
  for (let i = 0; i < buffer.length; i++) {
    for (let ch = 0; ch < numChannels; ch++) {
      const sample = Math.max(-1, Math.min(1, channels[ch][i]));
      view.setInt16(offset, sample < 0 ? sample * 0x8000 : sample * 0x7fff, true);
      offset += 2;
    }
  }

  return new Blob([arrayBuffer], { type: "audio/wav" });
}

function writeString(view: DataView, offset: number, str: string) {
  for (let i = 0; i < str.length; i++) {
    view.setUint8(offset + i, str.charCodeAt(i));
  }
}

function blobToBase64(blob: Blob): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => {
      const result = reader.result as string;
      // 移除 data:audio/wav;base64, 前缀
      const base64 = result.split(",")[1] || result;
      resolve(base64);
    };
    reader.onerror = reject;
    reader.readAsDataURL(blob);
  });
}

const clearAudio = () => {
  if (audioPreview.value) URL.revokeObjectURL(audioPreview.value);
  audioFile.value = null;
  audioPreview.value = "";
  resultUrl.value = "";
};

const generate = async () => {
  if (!text.value.trim() || !audioFile.value) return;
  loading.value = true;
  try {
    const reader = new FileReader();
    let base64 = await new Promise<string>((resolve) => {
      reader.onload = (e) => resolve((e.target?.result as string).split(",")[1]);
      reader.readAsDataURL(audioFile.value!);
    });
    let actualInputFormat = inputFormat.value;

    // 如果输入格式不是 wav 或 mp3，自动转换为 wav
    if (!["wav", "mp3"].includes(inputFormat.value)) {
      console.log(`[VoiceClone] ${inputFormat.value} 格式不支持，自动转换为 wav...`);
      try {
        const converted = await convertToWav(audioFile.value!);
        base64 = converted.base64;
        actualInputFormat = "wav";
        console.log("[VoiceClone] 转换完成");
      } catch (err) {
        throw new Error("音频格式转换失败，请上传 wav 或 mp3 格式文件");
      }
    }

    // 转换后（如 mp3/m4a → wav 体积可能增大）再次校验 Base64 长度
    if (base64.length > 10 * 1024 * 1024) {
      throw new Error("参考音频 Base64 超过 10MB 上限，请缩短或压缩音频");
    }

    const audioBuffer = await voiceClone(text.value, base64, format.value, actualInputFormat);
    const blob = new Blob([audioBuffer], { type: `audio/${format.value}` });
    if (resultUrl.value) URL.revokeObjectURL(resultUrl.value);
    resultUrl.value = URL.createObjectURL(blob);
    taskHistory.value.unshift({ id: Math.random().toString(36).substr(2, 9), text: text.value, fileName: audioFile.value!.name, format: format.value, timestamp: new Date().toISOString() });
    if (taskHistory.value.length > 50) taskHistory.value.pop();
    saveHistory();
  } catch (error: any) {
    alert(`生成失败: ${error.message}`);
  } finally {
    loading.value = false;
  }
};

const formatDate = (iso: string) => { const d = new Date(iso); return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours().toString().padStart(2, "0")}:${d.getMinutes().toString().padStart(2, "0")}`; };
const loadHistoryItem = (item: TaskRecord) => { text.value = item.text; format.value = item.format as "wav" | "mp3"; showHistory.value = false; };
const deleteHistory = (id: string) => { taskHistory.value = taskHistory.value.filter((t) => t.id !== id); saveHistory(); };

const togglePlay = () => {
  if (!audioElement.value) return;
  if (isPlaying.value) audioElement.value.pause();
  else audioElement.value.play();
  isPlaying.value = !isPlaying.value;
};

const handleAudioEnded = () => { isPlaying.value = false; };

const downloadAudio = () => {
  if (!resultUrl.value) return;
  const a = document.createElement("a");
  a.href = resultUrl.value;
  a.download = `voice_clone.${format.value}`;
  a.click();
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
        <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-pink-500 to-rose-600 flex items-center justify-center">
          <UserCheck class="w-6 h-6 text-white" />
        </div>
        <div>
          <h1 class="text-lg font-bold text-white">音色克隆</h1>
          <p class="text-xs text-gray-400">mimo-v2.5-tts-voiceclone · 限时免费</p>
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
        class="absolute inset-0 z-50 flex items-center justify-center bg-pink-500/10 border-2 border-dashed border-pink-500 rounded-2xl m-4 pointer-events-none"
      >
        <div class="text-center">
          <Mic class="w-12 h-12 text-pink-400 mx-auto mb-3" />
          <p class="text-lg font-semibold text-white">释放音频文件以上传</p>
          <p class="text-sm text-gray-400">支持 WAV、MP3、M4A、FLAC、OGG 等格式</p>
        </div>
      </div>
      <div class="max-w-2xl mx-auto space-y-6">
        <div class="glass rounded-2xl p-6">
          <h3 class="text-sm font-medium text-gray-300 mb-4">1. 上传参考音频（3-10秒，清晰无噪音）</h3>
          <div v-if="!audioFile" class="border-2 border-dashed rounded-xl p-8 text-center transition-all duration-200 cursor-pointer" :class="dragOver ? 'border-pink-500 bg-pink-500/10' : 'border-white/10 hover:border-white/20'">
            <div class="w-12 h-12 rounded-xl bg-gradient-to-br from-pink-500/20 to-rose-600/20 flex items-center justify-center mx-auto mb-3">
              <Mic class="w-6 h-6 text-pink-400" />
            </div>
            <p class="text-sm text-gray-400 mb-3">拖拽音频文件到此处</p>
            <label class="inline-flex items-center gap-2 px-4 py-2 bg-pink-600 hover:bg-pink-700 text-white rounded-lg cursor-pointer text-sm transition-all">
              <Upload class="w-4 h-4" /> 选择音频
              <input type="file" accept="audio/*" class="hidden" @change="handleFileSelect" />
            </label>
          </div>
          <div v-else class="flex items-center gap-4 p-4 bg-white/5 rounded-xl">
            <audio :src="audioPreview" controls class="flex-1" />
            <button @click="clearAudio" class="p-2 text-gray-400 hover:text-red-400 transition-colors"><X class="w-5 h-5" /></button>
          </div>
          <p v-if="audioFile" class="text-xs text-gray-500 mt-3">拖拽新音频文件可替换</p>
        </div>

        <div class="glass rounded-2xl p-6">
          <h3 class="text-sm font-medium text-gray-300 mb-4">2. 输入要合成的文本</h3>
          <textarea v-model="text" rows="4" class="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-pink-500 resize-none transition-all" placeholder="输入要合成的文本..." />
        </div>

        <div class="glass rounded-xl p-4">
          <div class="flex items-center justify-between">
            <span class="text-sm text-gray-300">输出格式</span>
            <div class="flex gap-2">
              <button @click="format = 'wav'" class="px-3 py-1.5 rounded-lg text-sm transition-all" :class="format === 'wav' ? 'bg-pink-600 text-white' : 'bg-white/5 text-gray-400 hover:text-white'">WAV</button>
              <button @click="format = 'mp3'" class="px-3 py-1.5 rounded-lg text-sm transition-all" :class="format === 'mp3' ? 'bg-pink-600 text-white' : 'bg-white/5 text-gray-400 hover:text-white'">MP3</button>
            </div>
          </div>
        </div>

        <button @click="generate" :disabled="!text.trim() || !audioFile || loading" class="w-full flex items-center justify-center gap-2 px-6 py-4 bg-gradient-to-r from-pink-600 to-rose-600 hover:from-pink-700 hover:to-rose-700 text-white rounded-xl transition-all disabled:opacity-50 shadow-lg shadow-pink-500/25">
          <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
          <UserCheck v-else class="w-5 h-5" /> {{ loading ? "克隆中..." : "开始克隆音色" }}
        </button>

        <div v-if="resultUrl" class="glass rounded-2xl p-6">
          <h3 class="text-lg font-semibold text-white mb-4">克隆结果</h3>
          <audio ref="audioElement" :src="resultUrl" @ended="handleAudioEnded" class="hidden" />
          <div class="flex items-center justify-center gap-4">
            <button @click="togglePlay" class="w-12 h-12 rounded-full bg-pink-600 hover:bg-pink-700 flex items-center justify-center transition-all">
              <Pause v-if="isPlaying" class="w-6 h-6 text-white" />
              <Play v-else class="w-6 h-6 text-white" />
            </button>
            <div class="flex-1 h-2 bg-white/10 rounded-full overflow-hidden"><div class="h-full bg-pink-500 rounded-full" style="width: 100%" /></div>
            <button @click="downloadAudio" class="flex items-center gap-2 px-4 py-2 bg-white/5 hover:bg-white/10 text-white rounded-lg transition-all">
              <Download class="w-4 h-4" /> 下载
            </button>
          </div>
        </div>

        <div class="glass rounded-2xl p-6">
          <h3 class="text-lg font-semibold text-white mb-4">使用提示</h3>
          <ul class="space-y-2 text-sm text-gray-400">
            <li class="flex items-start gap-2"><span class="text-pink-400">•</span> 参考音频建议 3-10 秒，清晰无噪音</li>
            <li class="flex items-start gap-2"><span class="text-pink-400">•</span> 克隆效果取决于音频样本质量</li>
            <li class="flex items-start gap-2"><span class="text-pink-400">•</span> 支持 WAV、MP3、M4A、FLAC、OGG 等格式</li>
            <li class="flex items-start gap-2"><span class="text-pink-400">•</span> 限时免费，不消耗 Token Plan 额度</li>
          </ul>
        </div>
      </div>
      </div>

      <!-- History Panel -->
      <Transition name="slide">
        <div v-if="showHistory" class="w-72 border-l border-white/10 bg-black/30 flex flex-col overflow-hidden">
          <div class="p-3 border-b border-white/10 flex items-center justify-between">
            <span class="text-sm font-medium text-white">历史任务</span>
            <button @click="showHistory = false" class="p-1 text-gray-400 hover:text-white transition-colors"><X class="w-4 h-4" /></button>
          </div>
          <div class="flex-1 overflow-y-auto p-2 space-y-1">
            <div v-if="taskHistory.length === 0" class="p-4 text-center text-gray-500 text-sm">暂无历史记录</div>
            <button v-for="item in taskHistory" :key="item.id" @click="loadHistoryItem(item)" class="w-full text-left p-3 rounded-xl transition-all group hover:bg-white/5 border border-transparent">
              <div class="text-sm text-white truncate">{{ item.text.substring(0, 30) }}...</div>
              <div class="text-xs text-gray-400 truncate mt-1">音频: {{ item.fileName }}</div>
              <div class="flex items-center justify-between mt-1">
                <span class="text-xs text-gray-500">{{ formatDate(item.timestamp) }}</span>
                <button @click.stop="deleteHistory(item.id)" class="p-1 text-gray-600 hover:text-red-400 opacity-0 group-hover:opacity-100 transition-all"><Trash2 class="w-3 h-3" /></button>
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