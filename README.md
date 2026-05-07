# 万能视频下载网站

基于 FastAPI + Vue3 的跨平台视频下载工具，支持 YouTube、Bilibili、抖音等多个主流平台的视频解析与下载。

## 项目架构

```
┌─────────────────────────────────────────────┐
│                 用户浏览器                     │
│  Vue3 + Vite + Tailwind CSS                 │
│  URL输入 → 解析展示 → 格式选择 → 下载        │
└──────────────────┬──────────────────────────┘
                   │ HTTP API
┌──────────────────┴──────────────────────────┐
│              FastAPI 后端                     │
│  /api/parse      → 解析视频信息              │
│  /api/download   → 服务端下载并提供文件       │
│  /api/direct-url → 获取视频直链              │
│  /api/thumbnail  → 代理缩略图                │
└──────────┬──────────────────────────────────┘
           │
┌──────────┴──────────┐
│   yt-dlp 封装层      │
│   extract_info()     │
│   download_video()   │
│   get_direct_url()   │
│   抖音专用解析模块    │
└─────────────────────┘
```

## 技术栈

| 层次 | 技术 |
|------|------|
| 前端框架 | Vue 3 + Vite |
| CSS 框架 | Tailwind CSS |
| 后端框架 | FastAPI (Python) |
| 核心能力 | yt-dlp（支持 1800+ 网站） |
| 设计系统 | Vercel Geist 风格 |

## 功能特性

- **多平台支持**：基于 yt-dlp 支持 YouTube、Bilibili、抖音、TikTok、Twitter/X、Instagram 等主流平台
- **B站高清下载**：WBI 签名认证 + try_look 参数，无需 Cookie 即可下载 8K/4K/1080P 高清视频
- **下载格式选项**：视频+音频 / 仅视频 / 仅音频，策略模式实现，符合开闭原则
- **AI 视频总结**：基于 DeepSeek API，提供总结摘要、字幕文本、思维导图、AI 问答 4 个 Tab，SSE 流式输出
- **URL 自动补全**：自动补全 https:// 协议头，bilibili.com 自动补全 www 子域名
- **抖音专用解析**：针对抖音平台实现独立解析模块，绕过 yt-dlp 兼容性问题
- **服务端代理下载**：视频通过后端代理下载，解决防盗链问题
- **格式选择**：自动列出所有可用清晰度和格式，支持按分辨率排序
- **缩略图代理**：后端代理加载视频缩略图，避免跨域问题
- **下载历史**：基于 localStorage 的本地下载历史记录
- **响应式设计**：移动端适配，触屏友好
- **Vercel 风格 UI**：黑白主色调，Geist 字体系统，shadow-border 设计语言

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/parse` | POST | 解析视频信息（标题、缩略图、格式列表、下载模式等） |
| `/api/direct-url` | POST | 获取视频直链 |
| `/api/download` | POST | 服务端下载视频并返回文件流（支持 mode 参数） |
| `/api/thumbnail` | GET | 代理加载视频缩略图 |
| `/api/summarize` | POST | AI 视频总结（SSE 流式） |
| `/api/chat` | POST | AI 视频问答（SSE 流式） |

## 项目结构

```
video-downloader/
├── backend/                 # FastAPI 后端
│   ├── main.py              # 入口 + 路由 + 静态文件服务
│   ├── downloader.py        # yt-dlp 封装 + 抖音/B站专用解析
│   ├── summarizer.py        # AI 总结模块（字幕提取 + DeepSeek API）
│   ├── api_summarize.py     # AI 总结 API 路由（SSE 流式）
│   ├── requirements.txt     # Python 依赖
│   ├── .env                 # 环境变量配置
│   └── downloads/           # 临时下载目录
├── frontend/                # Vue3 前端
│   ├── src/
│   │   ├── App.vue          # 根组件
│   │   ├── components/      # 10 个 UI 组件
│   │   └── api/             # API 封装
│   ├── dist/                # 构建产物
│   └── package.json
├── doc/                     # 设计文档
├── DESIGN.md                # UI 设计系统
└── .gitignore
```

## 快速启动

### 后端

```bash
cd backend
pip install -r requirements.txt
python main.py
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

访问 `http://localhost:5173` 即可使用。

## 环境变量

在 `backend/.env` 中配置：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
```
