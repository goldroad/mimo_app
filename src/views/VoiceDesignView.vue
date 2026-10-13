<script setup lang="ts">
import { ref, onMounted } from "vue";
import { Palette, Loader2, Download, Play, Pause, Clock, Trash2, X } from "lucide-vue-next";
import { voiceDesign } from "../api/client";

interface TaskRecord {
  id: string;
  text: string;
  description: string;
  format: string;
  timestamp: string;
}

const HISTORY_KEY = "mimo_voicedesign_history";
const text = ref("您好，欢迎来到小米智能客服中心。我是您的专属助手，很高兴为您服务。请问有什么可以帮助您的吗？");
const description = ref("温柔知性的女性声音，语速适中，带有亲切感");
const format = ref<"wav" | "mp3">("wav");
const loading = ref(false);
const resultUrl = ref("");
const isPlaying = ref(false);
const audioElement = ref<HTMLAudioElement | null>(null);
const showHistory = ref(false);
const taskHistory = ref<TaskRecord[]>([]);

const loadHistory = () => { try { const saved = localStorage.getItem(HISTORY_KEY); if (saved) taskHistory.value = JSON.parse(saved); } catch {} };
const saveHistory = () => { localStorage.setItem(HISTORY_KEY, JSON.stringify(taskHistory.value)); };
onMounted(() => { loadHistory(); });

const presets = [
  // 女声类
  { name: "温柔女主播", desc: "温柔知性的女性新闻主播，语调专业权威" },
  { name: "活泼童声", desc: "活泼可爱的小女孩声音，充满童真童趣" },
  { name: "甜美女声", desc: "甜美可爱的年轻女性声音，语气温柔亲切" },
  { name: "御姐音", desc: "成熟稳重的女性声音，带有威严感和领导力" },
  { name: "清纯少女", desc: "清新脱俗的少女声音，纯净甜美" },
  { name: "知性女声", desc: "知性优雅的女性声音，适合有声书朗读" },
  // 男声类
  { name: "沉稳男声", desc: "沉稳大气的男性声音，适合纪录片旁白" },
  { name: "磁性男声", desc: "低沉磁性的男性嗓音，充满魅力" },
  { name: "阳光少年", desc: "阳光活力的少年声音，朝气蓬勃" },
  { name: "儒雅男声", desc: "温文尔雅的男性声音，书卷气十足" },
  { name: "浑厚男声", desc: "浑厚有力的男性声音，适合广告配音" },
  // 特色类
  { name: "AI助手", desc: "清脆悦耳的电子音，带有轻微的科技感" },
  { name: "东北大姐", desc: "热情豪爽的东北女声，带有明显的东北口音" },
  { name: "播音员", desc: "标准的播音腔，字正腔圆，清晰有力" },
  { name: "电台DJ", desc: "温暖亲切的电台主持人声音，娓娓道来" },
  { name: "故事大王", desc: "绘声绘色的讲故事声音，富有感染力" },
  // 场景类
  { name: "客服专员", desc: "专业耐心的客服声音，礼貌周到" },
  { name: "教师", desc: "清晰标准的教师声音，适合教学讲解" },
  { name: "导游", desc: "热情洋溢的导游声音，生动有趣" },
];

const selectPreset = (preset: typeof presets[0]) => { description.value = preset.desc; };

const generate = async () => {
  if (!text.value.trim() || !description.value.trim()) return;
  loading.value = true;
  try {
    const audioBuffer = await voiceDesign(text.value, description.value, format.value);
    const blob = new Blob([audioBuffer], { type: `audio/${format.value}` });
    if (resultUrl.value) URL.revokeObjectURL(resultUrl.value);
    resultUrl.value = URL.createObjectURL(blob);
    taskHistory.value.unshift({ id: Math.random().toString(36).substr(2, 9), text: text.value, description: description.value, format: format.value, timestamp: new Date().toISOString() });
    if (taskHistory.value.length > 50) taskHistory.value.pop();
    saveHistory();
  } catch (error: any) {
    alert(`生成失败: ${error.message}`);
  } finally {
    loading.value = false;
  }
};

const formatDate = (iso: string) => { const d = new Date(iso); return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours().toString().padStart(2, "0")}:${d.getMinutes().toString().padStart(2, "0")}`; };
const loadHistoryItem = (item: TaskRecord) => { text.value = item.text; description.value = item.description; format.value = item.format as "wav" | "mp3"; showHistory.value = false; };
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
  a.download = `voice_design.${format.value}`;
  a.click();
};
</script>

<template>
  <div class="h-full flex flex-col">
    <header class="p-4 border-b border-white/10 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-violet-500 to-purple-600 flex items-center justify-center">
          <Palette class="w-6 h-6 text-white" />
        </div>
        <div>
          <h1 class="text-lg font-bold text-white">音色设计</h1>
          <p class="text-xs text-gray-400">mimo-v2.5-tts-voicedesign · 限时免费</p>
        </div>
      </div>
      <button @click="showHistory = !showHistory" class="flex items-center gap-2 px-4 py-2 text-sm text-gray-400 hover:text-white hover:bg-white/5 rounded-lg transition-all">
        <Clock class="w-4 h-4" /> 历史任务
      </button>
    </header>

    <div class="flex-1 flex overflow-hidden">
      <div class="flex-1 overflow-y-auto p-6">
      <div class="max-w-2xl mx-auto space-y-6">
        <div class="glass rounded-2xl p-6">
          <h3 class="text-sm font-medium text-gray-300 mb-4">预设音色（点击选择）</h3>
          <div class="grid grid-cols-2 md:grid-cols-3 gap-3">
            <button v-for="preset in presets" :key="preset.name" @click="selectPreset(preset)" class="p-3 text-left bg-white/5 rounded-xl hover:bg-white/10 border border-white/5 hover:border-violet-500/30 transition-all" :class="description === preset.desc ? 'border-violet-500 bg-violet-500/10' : ''">
              <div class="text-sm font-medium text-white">{{ preset.name }}</div>
              <div class="text-xs text-gray-400 mt-1 line-clamp-2">{{ preset.desc }}</div>
            </button>
          </div>
        </div>

        <div class="glass rounded-2xl p-6">
          <h3 class="text-sm font-medium text-gray-300 mb-4">音色描述</h3>
          <textarea v-model="description" rows="2" class="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-violet-500 resize-none transition-all" placeholder="描述你想要的音色特征..." />
          <p class="mt-2 text-xs text-gray-500">提示：描述越详细，生成的音色越符合预期</p>
        </div>

        <div class="glass rounded-2xl p-6">
          <h3 class="text-sm font-medium text-gray-300 mb-4">合成文本</h3>
          <textarea v-model="text" rows="4" class="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-violet-500 resize-none transition-all" placeholder="输入要合成的文本..." />
        </div>

        <div class="glass rounded-xl p-4">
          <div class="flex items-center justify-between">
            <span class="text-sm text-gray-300">输出格式</span>
            <div class="flex gap-2">
              <button @click="format = 'wav'" class="px-3 py-1.5 rounded-lg text-sm transition-all" :class="format === 'wav' ? 'bg-violet-600 text-white' : 'bg-white/5 text-gray-400 hover:text-white'">WAV</button>
              <button @click="format = 'mp3'" class="px-3 py-1.5 rounded-lg text-sm transition-all" :class="format === 'mp3' ? 'bg-violet-600 text-white' : 'bg-white/5 text-gray-400 hover:text-white'">MP3</button>
            </div>
          </div>
        </div>

        <button @click="generate" :disabled="!text.trim() || !description.trim() || loading" class="w-full flex items-center justify-center gap-2 px-6 py-4 bg-gradient-to-r from-violet-600 to-purple-600 hover:from-violet-700 hover:to-purple-700 text-white rounded-xl transition-all disabled:opacity-50 shadow-lg shadow-violet-500/25">
          <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
          <Palette v-else class="w-5 h-5" /> {{ loading ? "生成中..." : "设计音色" }}
        </button>

        <div v-if="resultUrl" class="glass rounded-2xl p-6">
          <h3 class="text-lg font-semibold text-white mb-4">生成结果</h3>
          <audio ref="audioElement" :src="resultUrl" @ended="handleAudioEnded" class="hidden" />
          <div class="flex items-center justify-center gap-4">
            <button @click="togglePlay" class="w-12 h-12 rounded-full bg-violet-600 hover:bg-violet-700 flex items-center justify-center transition-all">
              <Pause v-if="isPlaying" class="w-6 h-6 text-white" />
              <Play v-else class="w-6 h-6 text-white" />
            </button>
            <div class="flex-1 h-2 bg-white/10 rounded-full overflow-hidden"><div class="h-full bg-violet-500 rounded-full" style="width: 100%" /></div>
            <button @click="downloadAudio" class="flex items-center gap-2 px-4 py-2 bg-white/5 hover:bg-white/10 text-white rounded-lg transition-all">
              <Download class="w-4 h-4" /> 下载
            </button>
          </div>
        </div>

        <div class="glass rounded-2xl p-6">
          <h3 class="text-lg font-semibold text-white mb-4">功能特点</h3>
          <div class="grid grid-cols-2 gap-3">
            <div v-for="feature in [{ title: '文本描述', desc: '用一句话描述想要的音色' }, { title: '快速生成', desc: '几秒钟创建全新音色' }, { title: '多样选择', desc: '支持各种风格和特征' }, { title: '完全免费', desc: '限时免费使用' }]" :key="feature.title" class="p-3 bg-white/5 rounded-xl">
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
            <button @click="showHistory = false" class="p-1 text-gray-400 hover:text-white transition-colors"><X class="w-4 h-4" /></button>
          </div>
          <div class="flex-1 overflow-y-auto p-2 space-y-1">
            <div v-if="taskHistory.length === 0" class="p-4 text-center text-gray-500 text-sm">暂无历史记录</div>
            <button v-for="item in taskHistory" :key="item.id" @click="loadHistoryItem(item)" class="w-full text-left p-3 rounded-xl transition-all group hover:bg-white/5 border border-transparent">
              <div class="text-sm text-white truncate">{{ item.description }}</div>
              <div class="text-xs text-gray-400 truncate mt-1">{{ item.text.substring(0, 40) }}...</div>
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