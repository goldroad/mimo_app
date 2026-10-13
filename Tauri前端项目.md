# CLAUDE.md — 技术栈规范

## 核心原则

**界面美观优先，编译运行简单优先。** 所有技术选型按以下两条轴排序：

1. 成品颜值（UI/UX 天花板）
2. `一条命令编译 → 双击 exe 运行` 的链路可靠性

编码难度不在考虑范围——代码由 AI 生成。

---

## 桌面应用

### 强制技术栈

| 层 | 技术 | 理由 |
|----|------|------|
| 壳 | **Tauri 2.x** | 5MB 产物、零依赖、Rust 编译器报错精确到行 |
| 前端 | **Vue 3 + TypeScript** | 已有积累，不做切换 |
| 样式 | **TailwindCSS + shadcn-vue** | 现代组件库直接产出生产级 UI |
| 状态 | **Pinia** | Vue 3 标配 |
| 打包 | `tauri build` | 一条命令出 .msi/.exe |

### 禁止使用

| 禁止 | 原因 |
|------|------|
| ❌ Tkinter / CustomTkinter | 90 年代控件，视觉上限低 |
| ❌ PyQt5 / PySide6 Widgets | 默认控件丑陋，QSS 调优高投入低回报 |
| ❌ Electron | 150MB+ 体积，违反"轻量"原则 |
| ❌ Flet | Material Design 天花板低于 Web 前端 |
| ❌ Python GUI 任何方案 | 已全面弃用 |

### 工程结构

```
project/
├── src-tauri/        # Rust 后端逻辑
├── src/              # Vue 3 前端
│   ├── components/
│   ├── views/
│   └── App.vue
├── package.json
├── vite.config.ts
├── tailwind.config.ts
└── Cargo.toml
```

### 启动与编译

```bash
npm create tauri-app@latest       # 脚手架
cd project && npm install
tauri dev                          # 开发热重载
tauri build                        # 编译 exe
```

---

## Web 应用

### 全栈项目

| 层 | 技术 | 理由 |
|----|------|------|
| 前端 | Vue 3 + Vite + TypeScript | 保持统一 |
| 样式 | TailwindCSS + shadcn-vue | 保持一致 |
| 后端 | **Python FastAPI** | 已有成熟积累（SecAgent、travel_agent、interview） |
| 数据库 | SQLite（轻量）或 PostgreSQL（正式） | — |
| 部署 | Docker Compose | 一条命令起服务 |

### 纯前端项目

```
Vue 3 + Vite + TailwindCSS
```

---

## AI / Agent 项目

| 场景 | 技术 | 理由 |
|------|------|------|
| Agent 框架 | **LangChain / LangGraph** | 已有 SecAgent、myagent、travel_agent 积累 |
| 向量数据库 | **ChromaDB** | 已有积累 |
| LLM 调用 | OpenAI SDK / Anthropic SDK | — |
| Web 暴露 | FastAPI | 统一后端 |
| 依赖管理 | Poetry 或 requirements.txt | — |

---

## Chrome 扩展

| 技术 | 说明 |
|------|------|
| **Manifest V3** | 强制，Manifest V2 已淘汰 |
| Vanilla JS / 轻量 Vue | 避免重型框架 |

---

## CLI 工具 / 脚本

| 语言 | 理由 |
|------|------|
| **Go** | 单文件编译、无运行时依赖、已有 code-review-agent 和 weakpass-scanner 积累 |
| Python（备选） | 仅当逻辑涉及 Python 专属生态库时使用 |

---

## 禁止事项

| 禁止 | 替代方案 |
|------|---------|
| ❌ 新建 Python GUI 项目 | Tauri + Vue 3 |
| ❌ 新建 Tkinter / PyQt 项目 | Tauri + Vue 3 |
| ❌ 新建 Electron 项目 | Tauri + Vue 3 |
| ❌ 在 Tauri 项目中引入 Python 后端 | Rust 侧实现或在 Vue 前端用 JS 实现 |

---

## 编译速查

| 项目类型 | 编译命令 | 产物 |
|---------|---------|------|
| Tauri 桌面应用 | `tauri build` | .msi / .exe (5MB) |
| Vue 前端 | `npm run build` | dist/ |
| Go CLI | `go build -o tool.exe` | .exe (单文件) |
| Python 脚本 | 不编译，直接 `python main.py` | — |

