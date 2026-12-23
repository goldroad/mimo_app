<script setup lang="ts">
import {
  MessageSquare,
  Image,
  Mic,
  Volume2,
  UserCheck,
  Palette,
  Settings,
  ChevronLeft,
  ChevronRight,
  Sparkles,
} from "lucide-vue-next";
import { computed } from "vue";
import { availableModels, resolveModel, isFreeModel } from "../api/client";

const TEXT_CANDIDATES = [
  "mimo-v2.6-pro",
  "mimo-v2.6-flash",
  "mimo-v2.6-pro-ultraspeed",
];

defineProps<{
  currentView: string;
  collapsed: boolean;
}>();

const emit = defineEmits<{
  "update:view": [view: string];
  "toggle-collapse": [];
}>();

// 模型 ID 以官方 /v1/models 同步结果为准；未同步时回退到内置默认 ID
const menuItems = computed(() =>
  [
    { id: "chat", label: "文字对话", icon: MessageSquare, model: "mimo-v2.6-pro", candidates: TEXT_CANDIDATES, free: false },
    { id: "multimodal", label: "多模态对话", icon: Image, model: "mimo-v2.6-pro", candidates: TEXT_CANDIDATES, free: false },
    { id: "asr", label: "音频识别", icon: Mic, model: "mimo-v2.5-asr", candidates: [] as string[], free: false },
    { id: "tts", label: "文字转音频", icon: Volume2, model: "mimo-v2.5-tts", candidates: [] as string[], free: true },
    { id: "voiceclone", label: "音色克隆", icon: UserCheck, model: "mimo-v2.5-tts-voiceclone", candidates: [] as string[], free: true },
    { id: "voicedesign", label: "音色设计", icon: Palette, model: "mimo-v2.5-tts-voicedesign", candidates: [] as string[], free: true },
  ].map((item) => {
    const model = resolveModel(item.model, item.candidates.length ? item.candidates : [item.model]);
    return {
      ...item,
      model,
      free: availableModels.value.length > 0 ? isFreeModel(model) : item.free,
    };
  })
);
</script>

<template>
  <aside
    class="flex flex-col h-screen transition-all duration-300 ease-in-out bg-black/20 backdrop-blur-xl border-r border-white/10"
    :class="collapsed ? 'w-16' : 'w-64'"
  >
    <div class="p-4 border-b border-white/10">
      <div class="flex items-center gap-3">
        <div
          class="w-8 h-8 rounded-lg bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center flex-shrink-0"
        >
          <Sparkles class="w-5 h-5 text-white" />
        </div>
        <Transition name="fade">
          <div v-if="!collapsed" class="overflow-hidden">
            <h1 class="text-lg font-bold gradient-text whitespace-nowrap">MiMo AI</h1>
            <p class="text-xs text-gray-400 whitespace-nowrap">八方网域-无涯</p>
          </div>
        </Transition>
      </div>
    </div>

    <nav class="flex-1 p-2 space-y-1 overflow-y-auto">
      <button
        v-for="item in menuItems"
        :key="item.id"
        @click="emit('update:view', item.id)"
        class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all duration-200 group"
        :class="[
          currentView === item.id
            ? 'bg-purple-500/20 text-purple-300 shadow-lg shadow-purple-500/10'
            : 'text-gray-400 hover:text-white hover:bg-white/5',
        ]"
      >
        <component
          :is="item.icon"
          class="w-5 h-5 flex-shrink-0 transition-transform group-hover:scale-110"
          :class="currentView === item.id ? 'text-purple-400' : ''"
        />
        <Transition name="fade">
          <div v-if="!collapsed" class="overflow-hidden">
            <div class="text-sm font-medium whitespace-nowrap flex items-center gap-1.5">
              {{ item.label }}
              <span v-if="item.free" class="px-1.5 py-0.5 text-[10px] font-bold rounded bg-gradient-to-r from-green-500 to-emerald-500 text-white leading-none">限免</span>
            </div>
            <div class="text-xs opacity-60 whitespace-nowrap">{{ item.model }}</div>
          </div>
        </Transition>
      </button>
    </nav>

    <div class="p-2 border-t border-white/10 space-y-1">
      <button
        @click="emit('update:view', 'settings')"
        class="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-all duration-200"
        :class="[
          currentView === 'settings'
            ? 'bg-purple-500/20 text-purple-300'
            : 'text-gray-400 hover:text-white hover:bg-white/5',
        ]"
      >
        <Settings class="w-5 h-5 flex-shrink-0" />
        <Transition name="fade">
          <span v-if="!collapsed" class="text-sm font-medium whitespace-nowrap">设置</span>
        </Transition>
      </button>

      <button
        @click="emit('toggle-collapse')"
        class="w-full flex items-center justify-center gap-3 px-3 py-2 rounded-xl text-gray-400 hover:text-white hover:bg-white/5 transition-all"
      >
        <ChevronLeft v-if="!collapsed" class="w-5 h-5" />
        <ChevronRight v-else class="w-5 h-5" />
      </button>
    </div>
  </aside>
</template>