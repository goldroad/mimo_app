# MiMo AI Desktop - Xiaomi MiMo V2.6 API 桌面应用

基于小米 MiMo V2.6（文本/多模态）+ V2.5（语音）系列 API 的多功能 AI 桌面应用，支持文本对话、多模态理解、语音识别、语音合成、音色克隆等。

Copyright: 八方网域-无涯

![.\images\pic1.jpg](images/pic1.jpg)



## 功能概览

### 文字对话（mimo-v2.6-pro）
- 旗舰推理模型，1.02T 总参数 / 42B 激活参数，1M 超长上下文
- 支持连续对话记忆，消息自动保存，刷新页面后自动恢复
- 支持查看对话历史，多对话管理（新建/切换/删除）
- 支持显示思考过程（默认隐藏，可通过"显示思考"复选框开启）
- 支持复制消息

### 多模态对话（mimo-v2.6-pro）
- 原生全模态感知，支持图像、视频、音频、文本的理解
- 支持拖拽上传：图片(jpg/png/gif/webp/bmp)、音频(wav/mp3/aac/flac)、视频(mp4/avi/mov/mkv)、文本(txt/md/json/csv/py/js...)
- 拖拽不支持的文件时会显示红色警告提示
- 支持连续对话记忆，支持上传多个文件同时提问

### 音频识别（mimo-v2.5-asr）
- 中英双语 + 多种方言识别
- 支持歌词转写、复杂声学环境
- 支持拖拽上传音频文件（WAV、MP3 等）
- 一键复制识别结果

### 文字转音频（mimo-v2.5-tts）
- 内置 9 款精品音色：
  - 中文：冰糖(女)、茉莉(女)、苏打(男)、白桦(男)
  - 英文：Mia(女)、Chloe(女)、Milo(男)、Dean(男)
- 支持 28 种风格控制：基础情绪、整体语调、音色定位、人设腔调、方言、场景等
- 支持 WAV / MP3 输出格式
- 在线播放 + 下载，限时免费

### 音色克隆（mimo-v2.5-tts-voiceclone）
- 基于 3-10 秒参考音频高保真复刻目标音色
- 支持拖拽上传参考音频
- 支持 WAV / MP3 输出格式
- 限时免费

### 音色设计（mimo-v2.5-tts-voicedesign）
- 通过一句话描述快速定义并生成全新音色
- 内置预设音色（温柔女主播、活泼童声、沉稳男声等）
- 支持 WAV / MP3 输出格式
- 限时免费

## API 端点配置

支持两种计费方式，通过下拉菜单切换，输入 API Key 时自动匹配：

| 模式 | 端点地址 | Key 前缀 | 说明 |
|------|---------|----------|------|
| 订阅计划 (Token Plan) | `https://token-plan-cn.xiaomimimo.com/v1` | `tp-` | 按 Token 消耗计费 |
| 按量付费 (Pay-as-you-go) | `https://api.xiaomimimo.com/v1` | `sk-` | 消耗账户余额 |

- 输入 `tp-` 开头的 Key 自动切换到订阅计划端点
- 输入 `sk-` 开头的 Key 自动切换到按量付费端点
- 测试连接成功后自动保存配置

定价详情：[MiMo API 定价说明](https://mimo.mi.com/docs/zh-CN/price/pay-as-you-go)

## 模型列表

### 语言模型（V2.6 系列）

| 模型 ID | 类型 | 说明 | 国内定价（输入/输出，元/百万tokens） |
|---------|------|------|------------|
| mimo-v2.6-pro | 全模态 | 旗舰推理，1.02T/42B激活，1M上下文，原生全模态 | ¥3.00 / ¥6.00 |
| mimo-v2.6-flash | 全模态 | 高性价比，适合高频调用与规模化任务 | ¥1.00 / ¥2.00 |
| mimo-v2.6-pro-ultraspeed | 文本 | 强实时交互场景（定制服务） | ¥30.00 / ¥60.00 |

> 缓存命中输入价格为上表的 1/120；支持批量推理（pro/flash 半价）。

### 语音模型（V2.5 系列）

| 模型 ID | 类型 | 说明 | Credit 消耗 |
|---------|------|------|------------|
| mimo-v2.5-asr | 音频 | 语音识别，中英双语+方言 | ¥0.5/小时 |
| mimo-v2.5-tts | 音频 | 语音合成，内置精品音色 | 目前免费 |
| mimo-v2.5-tts-voiceclone | 音频 | 音色克隆 | 目前免费 |
| mimo-v2.5-tts-voicedesign | 音频 | 音色设计 | 目前免费 |

## 技术栈

- **桌面壳**: Tauri 2.x (Rust)
- **前端框架**: Vue 3 + TypeScript
- **样式**: TailwindCSS 4.x
- **图标**: Lucide Vue Next
- **构建工具**: Vite 7.x
- **后端**: Rust (reqwest, tokio)

## 快速开始

### 方式一：直接运行（推荐）

双击 `mimo-app/MiMo AI.exe` 启动桌面应用。

### 方式二：开发模式

```bash
cd mimo-app
npm install
npm run tauri dev
```

或运行 `mimo-app/run.bat`。

### 方式三：打包构建

```bash
cd mimo-app
npm install
npm run tauri build
```

或运行 `mimo-app/build.bat`。

打包输出：
- `mimo-app/src-tauri/target/release/mimo-app.exe`
- `mimo-app/MiMo AI.exe`（根目录副本）

## 项目结构

```
mimo_ability/
├── .env                        # Python API配置
├── .gitignore
├── README.md
├── config.py                   # Python模型配置
├── alipay.jpg                  # 支付宝捐赠码（原图）
├── wechat.jpg                  # 微信捐赠码（原图）
├── demos/                      # Python演示文件
│   ├── base_demo.py
│   ├── demo_mimo_v2_6_pro.py
│   ├── demo_mimo_v2_5_asr.py
│   ├── demo_mimo_v2_5_tts.py
│   ├── demo_mimo_v2_5_tts_voiceclone.py
│   └── demo_mimo_v2_5_tts_voicedesign.py
└── mimo-app/                   # Tauri 桌面应用
    ├── MiMo AI.exe             # 打包产物
    ├── build.bat               # 打包脚本
    ├── run.bat                 # 开发运行脚本
    ├── package.json
    ├── public/
    │   ├── alipay.png          # 支付宝捐赠码
    │   └── wechat.png          # 微信捐赠码
    ├── src/
    │   ├── api/
    │   │   └── client.ts       # API客户端（双端点支持）
    │   ├── components/
    │   │   └── Sidebar.vue     # 侧边栏导航
    │   ├── views/
    │   │   ├── ChatView.vue        # 文字对话（含记忆+历史）
    │   │   ├── MultimodalView.vue  # 多模态对话（含记忆+拖拽）
    │   │   ├── AsrView.vue         # 音频识别（拖拽上传）
    │   │   ├── TtsView.vue         # 文字转音频
    │   │   ├── VoiceCloneView.vue  # 音色克隆（拖拽上传）
    │   │   ├── VoiceDesignView.vue # 音色设计
    │   │   └── SettingsView.vue    # 设置（端点+定价+捐赠）
    │   ├── App.vue
    │   ├── main.ts
    │   └── style.css
    ├── src-tauri/              # Rust 后端
    │   ├── src/
    │   │   ├── lib.rs
    │   │   └── main.rs
    │   ├── capabilities/       # Tauri权限配置
    │   │   └── default.json
    │   ├── icons/
    │   ├── Cargo.toml
    │   └── tauri.conf.json
    └── index.html
```

## 数据存储说明

### 本地数据存储路径（Windows）

本应用基于 Tauri 2.x + WebView2，所有 `localStorage` 数据（API Key、对话历史、任务记录等）均保存在 WebView2 的用户数据目录中，Windows 下的默认物理路径为：

```
%LOCALAPPDATA%\com.bafangwuyu.mimo-ai\
```

即 `C:\Users\<你的用户名>\AppData\Local\com.bafangwuyu.mimo-ai\`

其中 `com.bafangwuyu.mimo-ai` 来自 `tauri.conf.json` 中的 `identifier` 字段。

localStorage 的实际数据文件位于：

```
...\WebView2\User Data\Default\Local Storage\leveldb\
```

> 该目录下的文件为 LevelDB 格式的二进制文件，不可直接编辑。如需查看保存的数据，可在应用内按 F12 打开开发者工具，在 Console 中输入 `localStorage` 查看。

### API Key 存储

| 环境 | 存储方式 | 位置 | 说明 |
|------|---------|------|------|
| Tauri 桌面应用 | `localStorage` | key: `mimo_config` | 包含 `baseUrl`、`apiKey`、`mode`（订阅计划/按量付费），测试连接成功后自动保存 |
| Python Demo | `.env` 文件 | 环境变量 `MIMO_API_KEY`、`MIMO_BASE_URL` | 通过 `python-dotenv` 加载 |

> Rust 后端不持久化存储 API Key，仅在请求时从前端参数透传至 MiMo API。

### 对话历史存储

全部存储在浏览器 `localStorage` 中，无服务端或本地文件存储。每类功能对应独立的 localStorage key：

| 功能 | localStorage Key | 说明 |
|------|-----------------|------|
| 文字对话 | `mimo_chat_conversations` + `mimo_chat_current_id` | 支持多对话管理，自动保存 |
| 多模态对话 | `mimo_multimodal_conversations` + `mimo_chat_current_id` | 支持多对话管理，自动保存 |
| 语音合成 | `mimo_tts_history` | 最多保存 50 条记录 |
| 音色克隆 | `mimo_voiceclone_history` | 最多保存 50 条记录 |
| 音色设计 | `mimo_voicedesign_history` | 最多保存 50 条记录 |
| 语音识别 | `mimo_asr_history` | 最多保存 50 条记录 |

### 生成的语音文件存储

| 环境 | 存储方式 | 说明 |
|------|---------|------|
| Tauri 桌面应用 | 浏览器内存（Blob URL） | 语音数据仅存在于内存中，不写入本地文件；用户可手动点击"下载"按钮保存到本地（默认下载名：`tts_output.wav/mp3`、`voice_clone.wav/mp3`、`voice_design.wav/mp3`） |
| Python Demo | 本地文件 | 写入当前工作目录，文件名：`output_tts_demo.wav`、`output_voicedesign_demo.wav` |

> 桌面应用中，关闭页面或生成新音频时，旧的 Blob URL 会被释放，不会自动保存到磁盘。

## 注意事项

- **V2.5 文本模型已下线**：`mimo-v2.5-pro`、`mimo-v2.5` 已于北京时间 **2026年10月21日 10:00** 正式下线，请使用 `mimo-v2.6-pro` / `mimo-v2.6-flash`；V2.5 语音系列（ASR / TTS）不受影响，官方模型 ID 仍为 `mimo-v2.5-*`
- V2 系列模型（mimo-v2-pro, mimo-v2-omni, mimo-v2-tts）已于 2026年6月30日下线
- 语音系列（ASR / TTS / 音色克隆 / 音色设计）当前仍为 V2.5 版本，官方未发布 V2.6 语音模型
- TTS / 音色克隆 / 音色设计限时免费
- Token Plan 订阅夜间（0:00-8:00 北京时间）享受 0.8x 消耗系数（按量付费不适用）

## 许可证

MIT License
