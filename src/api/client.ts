// MiMo API Client
// Copyright: 八方网域-无涯

import { ref } from "vue";

const MODELS_CACHE_KEY = "mimo_models_cache";
const TEXT_MODEL_CANDIDATES = [
  "mimo-v2.6-pro",
  "mimo-v2.6-flash",
  "mimo-v2.6-pro-ultraspeed",
];
const FREE_TTS_MODELS = new Set([
  "mimo-v2.5-tts",
  "mimo-v2.5-tts-voiceclone",
  "mimo-v2.5-tts-voicedesign",
]);

interface ModelsCache {
  models: string[];
  baseUrl: string;
  updatedAt: string;
}

/** 当前端点下从官方 /v1/models 拉取的模型 ID（响应式） */
export const availableModels = ref<string[]>([]);
export const modelsUpdatedAt = ref<string>("");

export interface MiMoConfig {
  baseUrl: string;
  apiKey: string;
  /** "token-plan" | "pay-as-you-go" */
  mode?: string;
}

export interface ChatMessage {
  role: "system" | "user" | "assistant";
  content: string | Array<{ type: string; text?: string; image_url?: { url: string }; input_audio?: { data: string } }>;
}

export interface ChatCompletionRequest {
  model: string;
  messages: ChatMessage[];
  max_tokens?: number;
  temperature?: number;
  stream?: boolean;
}

const URL_MAP: Record<string, string> = {
  "token-plan": "https://token-plan-cn.xiaomimimo.com/v1",
  "pay-as-you-go": "https://api.xiaomimimo.com/v1",
};

const defaultConfig: MiMoConfig = {
  baseUrl: "https://token-plan-cn.xiaomimimo.com/v1",
  apiKey: "",
  mode: "token-plan",
};

/**
 * 根据 API Key 前缀自动推断 mode
 */
function inferModeFromKey(apiKey: string): "token-plan" | "pay-as-you-go" {
  if (apiKey.startsWith("tp-")) return "token-plan";
  if (apiKey.startsWith("sk-")) return "pay-as-you-go";
  return "token-plan";
}

/**
 * 同步 mode 和 baseUrl，确保两者一致
 */
function syncConfigMode(config: MiMoConfig): MiMoConfig {
  const mode = config.mode || "token-plan";
  const expectedUrl = URL_MAP[mode];
  if (expectedUrl && config.baseUrl !== expectedUrl) {
    console.log(`[MiMo] 同步 baseUrl: ${config.baseUrl} -> ${expectedUrl} (mode: ${mode})`);
    config.baseUrl = expectedUrl;
  }
  return config;
}

export function getConfig(): MiMoConfig {
  const saved = localStorage.getItem("mimo_config");
  if (saved) {
    try {
      const cfg = JSON.parse(saved);
      if (!cfg.mode) cfg.mode = "token-plan";
      // 根据 API Key 前缀校正 mode
      if (cfg.apiKey) {
        const inferredMode = inferModeFromKey(cfg.apiKey);
        if (cfg.mode !== inferredMode) {
          console.log(`[MiMo] 根据 API Key 前缀校正 mode: ${cfg.mode} -> ${inferredMode}`);
          cfg.mode = inferredMode;
        }
      }
      return syncConfigMode(cfg);
    } catch {
      return { ...defaultConfig };
    }
  }
  return { ...defaultConfig };
}

export function saveConfig(config: MiMoConfig): void {
  localStorage.setItem("mimo_config", JSON.stringify(config));
}

export function getClientBaseUrl(): string {
  const config = getConfig();
  const url = URL_MAP[config.mode || "token-plan"] || config.baseUrl;
  console.log(`[MiMo] 请求地址: ${url} (mode: ${config.mode})`);
  return url;
}

function getHeaders(): Record<string, string> {
  const config = getConfig();
  return {
    "api-key": config.apiKey,
    "Content-Type": "application/json",
  };
}

function readModelsCache(): ModelsCache | null {
  const saved = localStorage.getItem(MODELS_CACHE_KEY);
  if (!saved) return null;
  try {
    const cache = JSON.parse(saved) as ModelsCache;
    if (!Array.isArray(cache.models) || cache.baseUrl !== getClientBaseUrl()) return null;
    return cache;
  } catch {
    return null;
  }
}

/** 读取当前端点的本地模型缓存 */
export function loadCachedModels(): string[] {
  const cache = readModelsCache();
  availableModels.value = cache?.models ?? [];
  modelsUpdatedAt.value = cache?.updatedAt ?? "";
  return availableModels.value;
}

/** 从官方 GET /v1/models 拉取最新模型列表并缓存 */
export async function fetchModels(): Promise<string[]> {
  const url = `${getClientBaseUrl()}/models`;
  const response = await fetch(url, {
    method: "GET",
    headers: getHeaders(),
  });
  if (!response.ok) {
    const error = await response.text();
    throw new Error(`API Error ${response.status}: ${error}`);
  }
  const result = await response.json();
  const ids = Array.isArray(result?.data)
    ? result.data
        .map((item: any) => item?.id)
        .filter((id: any): id is string => typeof id === "string" && id.length > 0)
    : [];
  if (ids.length === 0) {
    throw new Error("官方 /v1/models 返回空模型列表");
  }
  availableModels.value = ids;
  modelsUpdatedAt.value = new Date().toISOString();
  localStorage.setItem(
    MODELS_CACHE_KEY,
    JSON.stringify({
      models: ids,
      baseUrl: getClientBaseUrl(),
      updatedAt: modelsUpdatedAt.value,
    } satisfies ModelsCache)
  );
  return ids;
}

/** 按官方可用列表解析模型 ID；文本模型在下线时可自动回退到同系列可用模型 */
export function resolveModel(preferred: string, candidates: string[] = [preferred]): string {
  const list = availableModels.value;
  if (list.length === 0) return preferred;
  if (list.includes(preferred)) return preferred;
  for (const id of candidates) {
    if (list.includes(id)) {
      console.warn(`[MiMo] 模型 ${preferred} 不在官方列表，回退到 ${id}`);
      return id;
    }
  }
  return preferred;
}

/** 语音等功能模型能力不可互换，若官方列表已无该模型则提前给出明确错误 */
function assertModelAvailable(modelId: string): void {
  const list = availableModels.value;
  if (list.length > 0 && !list.includes(modelId)) {
    throw new Error(`模型 ${modelId} 不在官方可用列表中，请到「设置」刷新模型列表`);
  }
}

export function isFreeModel(modelId: string): boolean {
  return FREE_TTS_MODELS.has(modelId);
}

loadCachedModels();

export async function chatCompletion(request: ChatCompletionRequest): Promise<any> {
  const url = `${getClientBaseUrl()}/chat/completions`;
  const payload = {
    ...request,
    model: resolveModel(request.model, TEXT_MODEL_CANDIDATES),
  };

  const response = await fetch(url, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`API Error ${response.status}: ${error}`);
  }

  return response.json();
}

export async function chatCompletionStream(
  request: ChatCompletionRequest,
  onChunk: (text: string) => void,
  onReasoning?: (text: string) => void
): Promise<void> {
  const url = `${getClientBaseUrl()}/chat/completions`;
  const payload = {
    ...request,
    model: resolveModel(request.model, TEXT_MODEL_CANDIDATES),
    stream: true,
  };

  const response = await fetch(url, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`API Error ${response.status}: ${error}`);
  }

  const reader = response.body?.getReader();
  if (!reader) throw new Error("No reader available");

  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() || "";

    for (const line of lines) {
      if (line.startsWith("data: ")) {
        const data = line.slice(6).trim();
        if (data === "[DONE]") return;

        try {
          const json = JSON.parse(data);
          const delta = json.choices?.[0]?.delta;

          if (delta?.content) {
            onChunk(delta.content);
          }
          if (delta?.reasoning_content && onReasoning) {
            onReasoning(delta.reasoning_content);
          }
        } catch {
          // Skip invalid JSON
        }
      }
    }
  }
}

export async function textToSpeech(
  text: string,
  style?: string,
  voice?: string,
  format: "wav" | "mp3" = "wav",
  tagStyle?: string
): Promise<ArrayBuffer> {
  const url = `${getClientBaseUrl()}/chat/completions`;

  const messages: ChatMessage[] = [];
  // 自然语言风格指令放在 user message 中
  if (style) {
    messages.push({ role: "user", content: style });
  } else {
    messages.push({ role: "user", content: "" });
  }
  // 标签控制放在 assistant content 开头
  const assistantContent = tagStyle ? `(${tagStyle})${text}` : text;
  messages.push({ role: "assistant", content: assistantContent });

  const model = "mimo-v2.5-tts";
  assertModelAvailable(model);
  const request = {
    model,
    messages,
    audio: {
      format,
      voice: voice || "mimo_default",
    },
  };

  const response = await fetch(url, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`API Error ${response.status}: ${error}`);
  }

  const result = await response.json();
  const audioData = result.choices?.[0]?.message?.audio?.data;

  if (!audioData) {
    throw new Error("No audio data in response");
  }

  const binaryString = atob(audioData);
  const bytes = new Uint8Array(binaryString.length);
  for (let i = 0; i < binaryString.length; i++) {
    bytes[i] = binaryString.charCodeAt(i);
  }
  return bytes.buffer;
}

export async function voiceClone(
  text: string,
  audioBase64: string,
  format: "wav" | "mp3" = "wav",
  inputFormat?: string
): Promise<ArrayBuffer> {
  const url = `${getClientBaseUrl()}/chat/completions`;

  // 官方音色克隆仅支持 wav / mp3 参考音频，且 Base64 字符串不超过 10 MB
  const mimeMap: Record<string, string> = {
    wav: "audio/wav",
    mp3: "audio/mpeg",
  };
  const inputMime = mimeMap[inputFormat || "wav"] || "audio/wav";

  const messages: ChatMessage[] = [
    { role: "user", content: "" },
    { role: "assistant", content: text },
  ];

  const model = "mimo-v2.5-tts-voiceclone";
  assertModelAvailable(model);
  const request = {
    model,
    messages,
    audio: {
      format,
      voice: `data:${inputMime};base64,${audioBase64}`,
    },
  };

  const response = await fetch(url, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`API Error ${response.status}: ${error}`);
  }

  const result = await response.json();
  const audioData = result.choices?.[0]?.message?.audio?.data;

  if (!audioData) {
    throw new Error("No audio data in response");
  }

  const binaryString = atob(audioData);
  const bytes = new Uint8Array(binaryString.length);
  for (let i = 0; i < binaryString.length; i++) {
    bytes[i] = binaryString.charCodeAt(i);
  }
  return bytes.buffer;
}

export async function voiceDesign(
  text: string,
  description: string,
  format: "wav" | "mp3" = "wav"
): Promise<ArrayBuffer> {
  const url = `${getClientBaseUrl()}/chat/completions`;

  const messages: ChatMessage[] = [
    { role: "user", content: description },
    { role: "assistant", content: text },
  ];

  const model = "mimo-v2.5-tts-voicedesign";
  assertModelAvailable(model);
  const request = {
    model,
    messages,
    audio: {
      format,
    },
  };

  const response = await fetch(url, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`API Error ${response.status}: ${error}`);
  }

  const result = await response.json();
  const audioData = result.choices?.[0]?.message?.audio?.data;

  if (!audioData) {
    throw new Error("No audio data in response");
  }

  const binaryString = atob(audioData);
  const bytes = new Uint8Array(binaryString.length);
  for (let i = 0; i < binaryString.length; i++) {
    bytes[i] = binaryString.charCodeAt(i);
  }
  return bytes.buffer;
}

export async function speechRecognition(
  audioBase64: string,
  audioFormat: string = "wav"
): Promise<string> {
  const url = `${getClientBaseUrl()}/chat/completions`;

  const messages: ChatMessage[] = [
    {
      role: "user",
      content: [
        {
          type: "input_audio",
          input_audio: {
            data: `data:audio/${audioFormat};base64,${audioBase64}`,
          },
        },
      ],
    },
  ];

  const model = "mimo-v2.5-asr";
  assertModelAvailable(model);
  const request = {
    model,
    messages,
  };

  const response = await fetch(url, {
    method: "POST",
    headers: getHeaders(),
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(`API Error ${response.status}: ${error}`);
  }

  const result = await response.json();
  const content = result.choices?.[0]?.message?.content;

  if (!content) {
    throw new Error("No recognition result in response");
  }

  return content;
}

export interface TestResult {
  success: boolean;
  error?: string;
  status?: number;
  url?: string;
  models?: string[];
}

export async function testConnection(): Promise<TestResult> {
  const url = `${getClientBaseUrl()}/chat/completions`;
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: getHeaders(),
      body: JSON.stringify({
        model: resolveModel("mimo-v2.6-pro", TEXT_MODEL_CANDIDATES),
        messages: [{ role: "user", content: "Hello" }],
        max_tokens: 10,
      }),
    });

    if (response.ok) {
      let models: string[] | undefined;
      try {
        models = await fetchModels();
      } catch (e) {
        console.warn("[MiMo] 连接成功但拉取 /v1/models 失败:", e);
      }
      return { success: true, url, models };
    }

    const errorText = await response.text();
    console.error(`[MiMo] 测试连接失败: ${response.status} ${errorText}`);
    return {
      success: false,
      error: `HTTP ${response.status}: ${errorText}`,
      status: response.status,
      url,
    };
  } catch (err: any) {
    const errorMsg = err?.message || String(err);
    console.error(`[MiMo] 测试连接异常: ${errorMsg}`);
    return {
      success: false,
      error: errorMsg,
      url,
    };
  }
}