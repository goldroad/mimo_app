<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from "vue";
import { Volume2, Loader2, Download, Play, Pause, Clock, Trash2, X } from "lucide-vue-next";
import { textToSpeech } from "../api/client";

interface TaskRecord {
  id: string;
  text: string;
  voice: string;
  style: string;
  format: string;
  timestamp: string;
}

const HISTORY_KEY = "mimo_tts_history";
const text = ref("你好！欢迎体验小米MiMo语音合成服务。今天天气真好，希望你有一个愉快的一天！");
const style = ref("");
const voice = ref("mimo_default");
const format = ref<"wav" | "mp3">("wav");
const loading = ref(false);
const audioUrl = ref("");
const isPlaying = ref(false);
const audioElement = ref<HTMLAudioElement | null>(null);
const showHistory = ref(false);
const taskHistory = ref<TaskRecord[]>([]);
const autoPlay = ref(true); // 生成后自动播放

const loadHistory = () => { try { const saved = localStorage.getItem(HISTORY_KEY); if (saved) taskHistory.value = JSON.parse(saved); } catch {} };
const saveHistory = () => { localStorage.setItem(HISTORY_KEY, JSON.stringify(taskHistory.value)); };
onMounted(() => { loadHistory(); });

// 预置音色列表（来源：MiMo官方文档）
const voices = [
  { value: "mimo_default", label: "MiMo默认", lang: "通用", gender: "-" },
  { value: "冰糖", label: "冰糖", lang: "中文", gender: "女" },
  { value: "茉莉", label: "茉莉", lang: "中文", gender: "女" },
  { value: "苏打", label: "苏打", lang: "中文", gender: "男" },
  { value: "白桦", label: "白桦", lang: "中文", gender: "男" },
  { value: "Mia", label: "Mia", lang: "英文", gender: "女" },
  { value: "Chloe", label: "Chloe", lang: "英文", gender: "女" },
  { value: "Milo", label: "Milo", lang: "英文", gender: "男" },
  { value: "Dean", label: "Dean", lang: "英文", gender: "男" },
];

// 检测输入文本的语言类型：pure_chinese / pure_english / mixed
const detectLanguage = (inputText: string): "pure_chinese" | "pure_english" | "mixed" => {
  if (!inputText.trim()) return "mixed";
  const chineseRegex = /[\u4e00-\u9fff\u3400-\u4dbf]/g;
  const englishRegex = /[a-zA-Z]/g;
  const chineseChars = (inputText.match(chineseRegex) || []).length;
  const englishChars = (inputText.match(englishRegex) || []).length;
  if (chineseChars > 0 && englishChars === 0) return "pure_chinese";
  if (chineseChars === 0 && englishChars > 0) return "pure_english";
  return "mixed";
};

// 根据语言类型过滤音色列表
const filteredVoices = computed(() => {
  const langType = detectLanguage(text.value);
  if (langType === "pure_chinese") return voices.filter(v => v.lang === "中文" || v.lang === "通用");
  if (langType === "pure_english") return voices.filter(v => v.lang === "英文" || v.lang === "通用");
  return voices; // 混合输入不限制
});

// 当过滤后的音色列表变化时，确保当前选中的音色有效
watch(filteredVoices, (newVoices) => {
  if (!newVoices.find(v => v.value === voice.value)) {
    voice.value = newVoices[0]?.value || "mimo_default";
  }
});

// 风格控制 - 两种方式：自然语言（user message）和标签控制（assistant content开头）
const styles = [
  { value: "", label: "默认风格", type: "none" as const },
  // 基础情绪 - 自然语言控制
  { value: "用轻快上扬的语调说话，语速稍快，带着压抑不住的激动与喜悦，声音明亮有活力", label: "开心", type: "natural" as const },
  { value: "用低沉缓慢的语调说话，声音略带哽咽，带着淡淡的忧伤与失落", label: "悲伤", type: "natural" as const },
  { value: "用急促有力的语调说话，语速偏快，语气严厉，带着压抑的怒意", label: "愤怒", type: "natural" as const },
  { value: "用平稳舒缓的语调说话，语速适中，语气平和，不带明显情绪起伏", label: "平静", type: "natural" as const },
  { value: "用平淡疏离的语调说话，语速均匀，语气冷淡，不带任何情感波动", label: "冷漠", type: "natural" as const },
  { value: "用高亢激昂的语调说话，语速偏快，声音明亮，带着满满的兴奋与热情", label: "兴奋", type: "natural" as const },
  { value: "用轻柔低沉的语调说话，语速稍慢，带着一丝委屈与无奈", label: "委屈", type: "natural" as const },
  // 整体语调 - 自然语言控制
  { value: "用温柔亲切的语调说话，声音柔和细腻，语速适中，带着关怀与暖意", label: "温柔", type: "natural" as const },
  { value: "用清冷疏离的语调说话，声音清亮，语速均匀，带着淡淡的距离感", label: "高冷", type: "natural" as const },
  { value: "用活泼俏皮的语调说话，语速偏快，声音明亮跳跃，带着青春活力", label: "活泼", type: "natural" as const },
  { value: "用严肃认真的语调说话，语速适中，声音沉稳，带着权威感", label: "严肃", type: "natural" as const },
  { value: "用慵懒随意的语调说话，语速偏慢，声音低沉，带着漫不经心的感觉", label: "慵懒", type: "natural" as const },
  { value: "用深沉浑厚的语调说话，语速偏慢，声音低沉有力，带着沧桑感", label: "深沉", type: "natural" as const },
  { value: "用干练利落的语调说话，语速适中，声音清晰有力，不拖泥带水", label: "干练", type: "natural" as const },
  // 音色定位 - 自然语言控制
  { value: "用富有磁性的嗓音说话，声音低沉浑厚，带着独特的魅力与吸引力", label: "磁性", type: "natural" as const },
  { value: "用醇厚饱满的嗓音说话，声音温润如玉，带着成熟的韵味", label: "醇厚", type: "natural" as const },
  { value: "用清亮悦耳的嗓音说话，声音明亮通透，如银铃般清脆", label: "清亮", type: "natural" as const },
  { value: "用甜美可爱的嗓音说话，声音柔软细腻，带着少女般的甜美", label: "甜美", type: "natural" as const },
  { value: "用略带沙哑的嗓音说话，声音低沉，带着独特的质感与故事感", label: "沙哑", type: "natural" as const },
  // 人设腔调 - 标签控制
  { value: "夹子音", label: "夹子音", type: "tag" as const },
  { value: "御姐音", label: "御姐音", type: "tag" as const },
  { value: "正太音", label: "正太音", type: "tag" as const },
  { value: "大叔音", label: "大叔音", type: "tag" as const },
  { value: "台湾腔", label: "台湾腔", type: "tag" as const },
  // 方言 - 标签控制
  { value: "东北话", label: "东北话", type: "tag" as const },
  { value: "四川话", label: "四川话", type: "tag" as const },
  { value: "河南话", label: "河南话", type: "tag" as const },
  { value: "粤语", label: "粤语", type: "tag" as const },
  // 场景 - 自然语言控制
  { value: "用专业权威的新闻播报风格，语速适中，吐字清晰，声音沉稳大气", label: "新闻播报", type: "natural" as const },
  { value: "用沉稳大气的纪录片旁白风格，语速偏慢，声音低沉浑厚，带着历史感", label: "纪录片旁白", type: "natural" as const },
  { value: "用深夜电台DJ的风格说话，语速偏慢，声音低沉磁性，带着温暖与陪伴感", label: "深夜电台", type: "natural" as const },
  { value: "用悄悄话的方式说话，声音极轻，语速偏慢，带着神秘感与亲密感", label: "悄悄话", type: "natural" as const },
];

// 获取当前选中风格的类型
const selectedStyleType = computed(() => {
  const found = styles.find(s => s.value === style.value);
  return found?.type || "none";
});

const generate = async () => {
  if (!text.value.trim()) return;
  loading.value = true;
  // 停止当前播放
  if (audioElement.value) {
    audioElement.value.pause();
    isPlaying.value = false;
  }
  try {
    // 根据风格类型决定传递方式
    const styleType = selectedStyleType.value;
    let naturalStyle: string | undefined;
    let tagStyle: string | undefined;
    
    if (style.value && styleType === "natural") {
      naturalStyle = style.value;
    } else if (style.value && styleType === "tag") {
      tagStyle = style.value;
    }
    
    const audioBuffer = await textToSpeech(text.value, naturalStyle, voice.value, format.value, tagStyle);
    const blob = new Blob([audioBuffer], { type: `audio/${format.value}` });
    if (audioUrl.value) URL.revokeObjectURL(audioUrl.value);
    audioUrl.value = URL.createObjectURL(blob);
    // 强制音频元素重新加载新源
    await nextTick();
    if (audioElement.value) {
      audioElement.value.load();
      // 生成后自动播放
      if (autoPlay.value) {
        audioElement.value.play();
        isPlaying.value = true;
      }
    }
    taskHistory.value.unshift({ id: Math.random().toString(36).substr(2, 9), text: text.value, voice: voice.value, style: style.value, format: format.value, timestamp: new Date().toISOString() });
    if (taskHistory.value.length > 50) taskHistory.value.pop();
    saveHistory();
  } catch (error: any) {
    alert(`生成失败: ${error.message}`);
  } finally {
    loading.value = false;
  }
};

const formatDate = (iso: string) => { const d = new Date(iso); return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours().toString().padStart(2, "0")}:${d.getMinutes().toString().padStart(2, "0")}`; };
const loadHistoryItem = (item: TaskRecord) => { text.value = item.text; voice.value = item.voice; style.value = item.style; format.value = item.format as "wav" | "mp3"; showHistory.value = false; };
const deleteHistory = (id: string) => { taskHistory.value = taskHistory.value.filter((t) => t.id !== id); saveHistory(); };

const togglePlay = () => {
  if (!audioElement.value) return;
  if (isPlaying.value) audioElement.value.pause();
  else audioElement.value.play();
  isPlaying.value = !isPlaying.value;
};

const handleAudioEnded = () => { isPlaying.value = false; };

const downloadAudio = () => {
  if (!audioUrl.value) return;
  const a = document.createElement("a");
  a.href = audioUrl.value;
  a.download = `tts_output.${format.value}`;
  a.click();
};
</script>

<template>
  <div class="h-full flex flex-col">
    <header class="p-4 border-b border-white/10 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-orange-500 to-red-600 flex items-center justify-center">
          <Volume2 class="w-6 h-6 text-white" />
        </div>
        <div>
          <h1 class="text-lg font-bold text-white">文字转音频</h1>
          <p class="text-xs text-gray-400">mimo-v2.5-tts · 限时免费</p>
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
          <label class="block text-sm font-medium text-gray-300 mb-2">合成文本</label>
          <textarea v-model="text" rows="4" class="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-orange-500 resize-none transition-all" placeholder="输入要合成的文本..." />
          <div class="mt-2 text-xs text-gray-500 text-right">{{ text.length }} 字</div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div class="glass rounded-xl p-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">音色选择</label>
            <select v-model="voice" class="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-orange-500">
              <option v-for="v in filteredVoices" :key="v.value" :value="v.value">{{ v.label }} ({{ v.lang }}/{{ v.gender }})</option>
            </select>
            <div class="mt-1 text-xs text-gray-500">
              <template v-if="detectLanguage(text) === 'pure_chinese'">纯中文输入 - 仅显示中文音色</template>
              <template v-else-if="detectLanguage(text) === 'pure_english'">纯英文输入 - 仅显示英文音色</template>
              <template v-else>中英混合/通用 - 显示全部音色</template>
            </div>
          </div>
          <div class="glass rounded-xl p-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">风格控制</label>
            <select v-model="style" class="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-orange-500">
              <option v-for="s in styles" :key="s.value" :value="s.value">{{ s.label }}</option>
            </select>
          </div>
          <div class="glass rounded-xl p-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">输出格式</label>
            <div class="flex gap-2">
              <button @click="format = 'wav'" class="flex-1 px-3 py-2 rounded-lg text-sm transition-all" :class="format === 'wav' ? 'bg-orange-600 text-white' : 'bg-white/5 text-gray-400 hover:text-white'">WAV</button>
              <button @click="format = 'mp3'" class="flex-1 px-3 py-2 rounded-lg text-sm transition-all" :class="format === 'mp3' ? 'bg-orange-600 text-white' : 'bg-white/5 text-gray-400 hover:text-white'">MP3</button>
            </div>
          </div>
          <div class="glass rounded-xl p-4">
            <label class="block text-sm font-medium text-gray-300 mb-2">播放设置</label>
            <label class="flex items-center gap-3 cursor-pointer group">
              <div class="relative">
                <input type="checkbox" v-model="autoPlay" class="sr-only peer" />
                <div class="w-10 h-6 bg-white/10 peer-checked:bg-orange-600 rounded-full transition-all"></div>
                <div class="absolute left-1 top-1 w-4 h-4 bg-white rounded-full peer-checked:translate-x-4 transition-transform"></div>
              </div>
              <span class="text-sm text-gray-300 group-hover:text-white transition-colors">生成后自动播放</span>
            </label>
          </div>
        </div>

        <button @click="generate" :disabled="!text.trim() || loading" class="w-full flex items-center justify-center gap-2 px-6 py-4 bg-gradient-to-r from-orange-600 to-red-600 hover:from-orange-700 hover:to-red-700 text-white rounded-xl transition-all disabled:opacity-50 shadow-lg shadow-orange-500/25">
          <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
          <Volume2 v-else class="w-5 h-5" /> {{ loading ? "生成中..." : "生成语音" }}
        </button>

        <div v-if="audioUrl" class="glass rounded-2xl p-6">
          <h3 class="text-lg font-semibold text-white mb-4">生成结果</h3>
          <audio ref="audioElement" :src="audioUrl" @ended="handleAudioEnded" class="hidden" />
          <div class="flex items-center justify-center gap-4">
            <button @click="togglePlay" class="w-12 h-12 rounded-full bg-orange-600 hover:bg-orange-700 flex items-center justify-center transition-all">
              <Pause v-if="isPlaying" class="w-6 h-6 text-white" />
              <Play v-else class="w-6 h-6 text-white" />
            </button>
            <div class="flex-1 h-2 bg-white/10 rounded-full overflow-hidden"><div class="h-full bg-orange-500 rounded-full" style="width: 100%" /></div>
            <button @click="downloadAudio" class="flex items-center gap-2 px-4 py-2 bg-white/5 hover:bg-white/10 text-white rounded-lg transition-all">
              <Download class="w-4 h-4" /> 下载
            </button>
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
              <div class="text-sm text-white truncate">{{ item.text.substring(0, 30) }}...</div>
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

/* 修复下拉菜单样式：option文字在深色主题下不可见 */
select {
  color-scheme: dark;
}

select option {
  background-color: #1a1a2e;
  color: #e0e0e0;
  padding: 8px 12px;
}

select option:hover,
select option:checked {
  background-color: #2d2d44;
  color: #ffffff;
}
</style>