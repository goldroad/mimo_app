<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import { Save, TestTube, CheckCircle, XCircle, Loader2, ExternalLink, Heart, RefreshCw } from "lucide-vue-next";
import { open } from "@tauri-apps/plugin-shell";
import {
  getConfig,
  saveConfig,
  testConnection,
  fetchModels,
  loadCachedModels,
  availableModels,
  modelsUpdatedAt,
  isFreeModel,
  type MiMoConfig,
} from "../api/client";

const config = ref<MiMoConfig>({
  baseUrl: "https://token-plan-cn.xiaomimimo.com/v1",
  apiKey: "",
  mode: "token-plan",
});

const testing = ref(false);
const testResult = ref<"success" | "error" | null>(null);
const testError = ref("");
const loadingModels = ref(false);
const modelError = ref("");
const modelsFromApi = ref(false);

// 内置模型说明，仅用于展示；模型 ID 列表以官方 /v1/models 为准
const builtinModelMeta: Record<string, { name: string; desc: string }> = {
  "mimo-v2.6-pro": { name: "旗舰全模态", desc: "1M上下文，最强Agent" },
  "mimo-v2.6-flash": { name: "经济全模态", desc: "高性价比，规模化调用" },
  "mimo-v2.6-pro-ultraspeed": { name: "超高速旗舰", desc: "强实时交互场景" },
  "mimo-v2.5-asr": { name: "语音识别", desc: "中英双语+方言" },
  "mimo-v2.5-tts": { name: "语音合成", desc: "精品音色，限时免费" },
  "mimo-v2.5-tts-voiceclone": { name: "音色克隆", desc: "高保真复刻，限时免费" },
  "mimo-v2.5-tts-voicedesign": { name: "音色设计", desc: "文本描述生成，限时免费" },
};

const fallbackModels = [
  "mimo-v2.6-pro",
  "mimo-v2.6-flash",
  "mimo-v2.5-asr",
  "mimo-v2.5-tts",
  "mimo-v2.5-tts-voiceclone",
  "mimo-v2.5-tts-voicedesign",
];

const displayedModels = computed(() =>
  availableModels.value.length > 0 ? availableModels.value : fallbackModels
);

const modelSourceLabel = computed(() => {
  if (modelsFromApi.value) return "官方 API 同步";
  if (availableModels.value.length > 0) return "本地缓存";
  return "内置列表（未同步官方）";
});

const modelUpdatedText = computed(() => {
  if (!modelsUpdatedAt.value) return "";
  const d = new Date(modelsUpdatedAt.value);
  return isNaN(d.getTime()) ? "" : `更新于 ${d.toLocaleString("zh-CN")}`;
});

const loadModels = async () => {
  loadCachedModels();
  if (!config.value.apiKey) {
    modelError.value = "配置 API Key 后可同步官方模型列表";
    return;
  }
  loadingModels.value = true;
  modelError.value = "";
  try {
    await fetchModels();
    modelsFromApi.value = true;
  } catch (e: any) {
    modelsFromApi.value = false;
    modelError.value = `同步失败：${e?.message || String(e)}`;
  } finally {
    loadingModels.value = false;
  }
};

const urlModes = [
  { value: "token-plan", label: "订阅计划 (Token Plan)", keyPrefix: "tp-", url: "https://token-plan-cn.xiaomimimo.com/v1" },
  { value: "pay-as-you-go", label: "按量付费 (Pay-as-you-go)", keyPrefix: "sk-", url: "https://api.xiaomimimo.com/v1" },
];

onMounted(() => {
  config.value = getConfig();
  loadModels();
});

/** Auto-switch URL mode based on API key prefix and auto-save */
const onApiKeyChange = () => {
  const key = config.value.apiKey.trim();
  if (key.startsWith("tp-")) {
    config.value.mode = "token-plan";
    config.value.baseUrl = "https://token-plan-cn.xiaomimimo.com/v1";
  } else if (key.startsWith("sk-")) {
    config.value.mode = "pay-as-you-go";
    config.value.baseUrl = "https://api.xiaomimimo.com/v1";
  }
  // 自动保存配置，确保 .exe 中 localStorage 数据一致
  saveConfig(config.value);
  modelsFromApi.value = false;
  loadCachedModels();
};

const onModeChange = () => {
  const mode = urlModes.find((m) => m.value === config.value.mode);
  if (mode) config.value.baseUrl = mode.url;
  // 自动保存配置
  saveConfig(config.value);
  modelsFromApi.value = false;
  loadCachedModels();
};

const handleSave = () => {
  saveConfig(config.value);
  alert("配置已保存");
  loadModels();
};

const openPricingLink = async () => {
  try {
    await open("https://mimo.mi.com/docs/zh-CN/price/pay-as-you-go");
  } catch (e) {
    console.error("Failed to open link:", e);
    // 降级方案：尝试使用window.open
    window.open("https://mimo.mi.com/docs/zh-CN/price/pay-as-you-go", "_blank");
  }
};

const openGitHubLink = async () => {
  try {
    await open("https://github.com/goldroad/mimo_app");
  } catch (e) {
    console.error("Failed to open GitHub link:", e);
    window.open("https://github.com/goldroad/mimo_app", "_blank");
  }
};

const handleTest = async () => {
  testing.value = true;
  testResult.value = null;
  testError.value = "";
  saveConfig(config.value);
  try {
    const result = await testConnection();
    testResult.value = result.success ? "success" : "error";
    if (!result.success) {
      testError.value = result.error || "未知错误";
      console.error("[MiMo] 测试连接失败:", result);
    }
    if (result.success) {
      saveConfig(config.value);
      if (result.models?.length) {
        modelsFromApi.value = true;
        modelError.value = "";
      } else {
        loadModels();
      }
    }
  } catch (err: any) {
    testResult.value = "error";
    testError.value = err?.message || String(err);
  } finally {
    testing.value = false;
  }
};
</script>

<template>
  <div class="h-full flex flex-col">
    <header class="p-6 border-b border-white/10">
      <h1 class="text-2xl font-bold gradient-text">设置</h1>
      <p class="text-sm text-gray-400 mt-1">配置 MiMo API 连接参数</p>
    </header>
    <div class="flex-1 overflow-y-auto p-6">
      <div class="max-w-2xl mx-auto space-y-6">
        <!-- Introduction -->
        <div class="glass rounded-2xl p-6 border border-purple-500/20">
          <h2 class="text-lg font-semibold text-white mb-3">关于本应用</h2>
          <p class="text-sm text-gray-300 leading-relaxed">
            开发这个应用的本意是用来展示小米MiMo模型的能力，基于此，付费用户可以开发很多应用，例如朗读、提取文字、语音对话等等功能。抛砖引玉，供君参考。
          </p>
        </div>

        <!-- API Config -->
        <div class="glass rounded-2xl p-6">
          <h2 class="text-lg font-semibold text-white mb-4">API 配置</h2>
          <div class="space-y-4">
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">API 端点模式</label>
              <select
                v-model="config.mode"
                @change="onModeChange"
                class="w-full px-4 py-3 bg-gray-800 border border-white/10 rounded-xl text-white focus:outline-none focus:ring-2 focus:ring-purple-500"
                style="background-color: #1f2937;"
              >
                <option v-for="mode in urlModes" :key="mode.value" :value="mode.value">
                  {{ mode.label }}
                </option>
              </select>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">API 连接地址</label>
              <input
                v-model="config.baseUrl"
                type="text"
                class="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                placeholder="请输入 API 连接地址"
              />
              <p class="text-xs text-gray-500 mt-1">可自主修改，选择模式时会自动填充默认地址</p>
            </div>
            <div>
              <label class="block text-sm font-medium text-gray-300 mb-2">API Key</label>
              <input
                v-model="config.apiKey"
                @input="onApiKeyChange"
                type="password"
                class="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-xl text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-purple-500"
                placeholder="tp- 或 sk- 开头的 API Key"
              />
              <p class="text-xs text-gray-500 mt-1">tp- 开头为订阅计划，sk- 开头为按量付费，系统将自动匹配端点</p>
            </div>
          </div>
          <div class="mt-6 flex items-center gap-4">
            <button
              @click="handleSave"
              class="flex items-center gap-2 px-6 py-3 bg-purple-600 hover:bg-purple-700 text-white rounded-xl transition-all"
            >
              <Save class="w-4 h-4" /> 保存配置
            </button>
            <button
              @click="handleTest"
              :disabled="testing"
              class="flex items-center gap-2 px-6 py-3 bg-white/5 hover:bg-white/10 text-white rounded-xl border border-white/10 transition-all disabled:opacity-50"
            >
              <Loader2 v-if="testing" class="w-4 h-4 animate-spin" />
              <TestTube v-else class="w-4 h-4" /> 测试连接
            </button>
            <transition name="fade">
              <div v-if="testResult" class="flex flex-col gap-1">
                <div class="flex items-center gap-2">
                  <CheckCircle v-if="testResult === 'success'" class="w-5 h-5 text-green-400" />
                  <XCircle v-else class="w-5 h-5 text-red-400" />
                  <span :class="testResult === 'success' ? 'text-green-400' : 'text-red-400'">
                    {{ testResult === "success" ? "连接成功，已自动保存" : "连接失败" }}
                  </span>
                </div>
                <p v-if="testError" class="text-xs text-red-400/80 ml-7 break-all">{{ testError }}</p>
              </div>
            </transition>
          </div>
        </div>

        <!-- Pricing -->
        <div class="glass rounded-2xl p-6">
          <h2 class="text-lg font-semibold text-white mb-4">定价说明</h2>
          <p class="text-sm text-gray-400 mb-3">了解 MiMo API 的计费方式和价格详情：</p>
          <button
            @click="openPricingLink"
            class="inline-flex items-center gap-2 px-4 py-2 bg-purple-600/20 hover:bg-purple-600/30 text-purple-300 rounded-lg transition-all border border-purple-500/20"
          >
            <ExternalLink class="w-4 h-4" /> 查看定价详情
          </button>
        </div>

        <!-- Latest Version -->
        <div class="glass rounded-2xl p-6">
          <h2 class="text-lg font-semibold text-white mb-4">查看最新版本</h2>
          <p class="text-sm text-gray-400 mb-3">获取最新版本，了解更新日志和新功能：</p>
          <button
            @click="openGitHubLink"
            class="inline-flex items-center gap-2 px-4 py-2 bg-gray-600/20 hover:bg-gray-600/30 text-gray-300 rounded-lg transition-all border border-gray-500/20"
          >
            <ExternalLink class="w-4 h-4" /> GitHub 仓库
          </button>
        </div>

        <!-- Supported Models -->
        <div class="glass rounded-2xl p-6">
          <div class="flex items-center justify-between gap-3 mb-2">
            <h2 class="text-lg font-semibold text-white">支持的模型</h2>
            <button
              @click="loadModels"
              :disabled="loadingModels"
              class="inline-flex items-center gap-1.5 px-3 py-1.5 bg-purple-600/20 hover:bg-purple-600/30 text-purple-300 rounded-lg text-xs transition-all border border-purple-500/20 disabled:opacity-50"
            >
              <RefreshCw class="w-3.5 h-3.5" :class="loadingModels ? 'animate-spin' : ''" />
              刷新模型列表
            </button>
          </div>
          <div class="text-xs text-gray-400 mb-3 flex flex-wrap items-center gap-2">
            <span :class="modelsFromApi ? 'text-green-400' : 'text-gray-400'">{{ modelSourceLabel }}</span>
            <span v-if="modelUpdatedText" class="text-gray-500">{{ modelUpdatedText }}</span>
          </div>
          <p v-if="modelError" class="text-xs text-amber-400/90 mb-3">{{ modelError }}</p>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div
              v-for="modelId in displayedModels"
              :key="modelId"
              class="p-3 bg-white/5 rounded-xl border border-white/5 hover:border-purple-500/30 transition-all"
            >
              <div class="font-medium text-white text-sm flex items-center gap-1.5">
                {{ builtinModelMeta[modelId]?.name || "可用模型" }}
                <span
                  v-if="isFreeModel(modelId)"
                  class="px-1.5 py-0.5 text-[10px] font-bold rounded bg-gradient-to-r from-green-500 to-emerald-500 text-white leading-none"
                >限免</span>
              </div>
              <div class="text-xs text-gray-400 mt-1">{{ builtinModelMeta[modelId]?.desc || "来自官方 /v1/models" }}</div>
              <div class="text-xs text-purple-400/60 mt-1 font-mono">{{ modelId }}</div>
            </div>
          </div>
        </div>

        <!-- Donate -->
        <div class="glass rounded-2xl p-6">
          <h2 class="text-lg font-semibold text-white mb-2 flex items-center gap-2">
            <Heart class="w-5 h-5 text-pink-400" /> 支持作者
          </h2>
          <p class="text-sm text-gray-400 mb-4">如果觉得有帮助，欢迎请作者喝杯咖啡</p>
          <div class="flex justify-center gap-8">
            <div class="text-center">
              <img src="/alipay.png" alt="支付宝" class="w-40 h-40 rounded-xl object-contain bg-white p-2" />
              <p class="text-xs text-gray-400 mt-2">支付宝</p>
            </div>
            <div class="text-center">
              <img src="/wechat.png" alt="微信" class="w-40 h-40 rounded-xl object-contain bg-white p-2" />
              <p class="text-xs text-gray-400 mt-2">微信</p>
            </div>
          </div>
        </div>

        <div class="text-center text-xs text-gray-500 py-4">八方网域-无涯 &copy; 2024-2026</div>
      </div>
    </div>
  </div>
</template>
