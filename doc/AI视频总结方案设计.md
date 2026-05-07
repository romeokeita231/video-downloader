# AI 视频总结 — 方案设计

> **状态：✅ 已实现**（2026-05）

## 一、功能概述

在视频解析完成后，提供 4 个 Tab 页面的 AI 分析面板：

| Tab      | 功能                                            | 说明                            |
| -------- | ----------------------------------------------- | ------------------------------- |
| 总结摘要 | AI 生成视频概述、内容大纲、核心要点、一句话总结 | 流式输出（SSE），Markdown 渲染  |
| 字幕文本 | 展示带时间戳的完整字幕列表                      | 支持展开/收起，下载 SRT/VTT/TXT |
| 思维导图 | AI 生成结构化内容，前端渲染为可交互思维导图     | 支持全屏、下载 PNG/SVG          |
| AI 问答  | 基于视频字幕内容的多轮对话                      | 流式输出（SSE）                 |

---

## 二、技术架构

```
┌─────────────────────────────────────────────────────┐
│                    前端 (Vue3)                        │
│  VideoResult.vue → VideoSummary.vue                  │
│  ┌───────────┬──────────┬──────────┬──────────┐     │
│  │ 总结摘要   │ 字幕文本  │ 思维导图  │ AI 问答  │     │
│  │ (Markdown) │ (列表)   │ (SVG)    │ (对话)   │     │
│  └───────────┴──────────┴──────────┴──────────┘     │
│         │          │          │          │           │
│         └──────────┴──────────┴──────────┘           │
│                        │ SSE                         │
└────────────────────────┼────────────────────────────┘
                         │
┌────────────────────────┼────────────────────────────┐
│                  后端 (FastAPI)                       │
│                                                      │
│  POST /api/summarize  (SSE 流式)                     │
│  ┌──────────────┐    ┌──────────────────┐           │
│  │ SubtitleExtractor │  │ VideoSummarizer │           │
│  │ - yt-dlp 字幕提取 │  │ - DeepSeek API  │           │
│  │ - B站 CC字幕 API  │  │ - 流式总结      │           │
│  │ - VTT 解析        │  │ - 思维导图生成  │           │
│  └──────────────┘    └──────────────────┘           │
│                                                      │
│  POST /api/chat  (SSE 流式)                          │
│  └── VideoSummarizer.chat_stream()                   │
└─────────────────────────────────────────────────────┘
```

---

## 三、后端设计

### 3.1 新增依赖（已安装）

```
# requirements.txt 新增
openai>=1.0.0
```

### 3.2 新增文件（已实现）

```
backend/
├── summarizer.py      # SubtitleExtractor + VideoSummarizer（已实现）
└── api_summarize.py   # /api/summarize + /api/chat 路由（已实现）
```

### 3.3 SubtitleExtractor

**职责**：从视频 URL 提取平台自带字幕

**输入**：`url: str`

**输出**：

```json
{
  "has_subtitle": true,
  "language": "zh-Hans",
  "subtitle_type": "manual",
  "segments": [
    {"start": 0.0, "end": 2.5, "text": "大家好"},
    {"start": 2.5, "end": 5.0, "text": "今天我们来聊聊..."}
  ],
  "full_text": "大家好 今天我们来聊聊..."
}
```

**提取策略**：

| 平台         | 策略                                                                      |
| ------------ | ------------------------------------------------------------------------- |
| B站          | 通过 `api.bilibili.com/x/v2/dm/view` 获取 CC 字幕（人工字幕优先）       |
| YouTube/其他 | yt-dlp `extract_info` 获取 subtitles + automatic_captions，人工字幕优先 |
| 抖音         | 当前无字幕，返回 `has_subtitle: false`                                  |

**语言优先级**：`zh-Hans > zh > zh-CN > en > ja > ko`

**字幕格式优先级**：`json3 > srv3 > vtt > ttml`

**VTT 解析**：正则匹配时间戳 `HH:MM:SS.mmm --> HH:MM:SS.mmm`，去重，去 HTML 标签

### 3.4 VideoSummarizer

**职责**：调用 DeepSeek API 生成总结/思维导图/问答

**初始化**：

```python
self.client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)
self.model = "deepseek-chat"
```

**三个核心方法**：

| 方法                             | 返回方式       | 说明                         |
| -------------------------------- | -------------- | ---------------------------- |
| `summarize_stream(text, lang)` | Generator[str] | 流式生成总结摘要             |
| `generate_mindmap(text, lang)` | str            | 一次性返回 Markdown 层级结构 |
| `chat_stream(text, question)`  | Generator[str] | 流式返回问答结果             |

**Prompt 设计**：

- **总结摘要**：要求输出「视频概述 → 内容大纲 → 核心知识要点 → 总结」四段结构
- **思维导图**：要求输出 Markdown 标题层级（`# ## ### ####`），节点文字简洁
- **AI 问答**：基于字幕内容回答，超出范围诚实告知

**字幕截断**：总结/思维导图截取前 15000 字符，问答截取前 12000 字符

### 3.5 API 路由

#### POST /api/summarize

**请求**：

```json
{
  "url": "https://www.bilibili.com/video/BV1xx411c7mD",
  "language": "zh"
}
```

**响应**：SSE 流，事件类型：

| event        | data                                                             | 说明              |
| ------------ | ---------------------------------------------------------------- | ----------------- |
| `subtitle` | `{has_subtitle, language, subtitle_type, segments, full_text}` | 字幕提取结果      |
| `summary`  | `"文本片段"`                                                   | 流式总结 token    |
| `mindmap`  | `{"markdown": "# 主题\n## 章节..."}`                           | 思维导图 Markdown |
| `done`     | `"[DONE]"`                                                     | 完成              |
| `error`    | `{"message": "..."}`                                           | 错误              |

**流程**：

1. 提取字幕 → 发送 `subtitle` 事件
2. 若无字幕 → 发送 `error` 事件，终止
3. 流式生成总结 → 逐 token 发送 `summary` 事件
4. 生成思维导图 → 发送 `mindmap` 事件
5. 发送 `done` 事件

#### POST /api/chat

**请求**：

```json
{
  "url": "https://...",
  "question": "这个视频的核心观点是什么？",
  "subtitle_text": ""
}
```

**响应**：SSE 流，事件类型：

| event      | data                   | 说明           |
| ---------- | ---------------------- | -------------- |
| `answer` | `"文本片段"`         | 流式回答 token |
| `done`   | `"[DONE]"`           | 完成           |
| `error`  | `{"message": "..."}` | 错误           |

**逻辑**：若 `subtitle_text` 为空，则先提取字幕；否则直接使用传入的字幕文本

### 3.6 main.py 修改（已实现）

```python
from api_summarize import router as summarize_router
app.include_router(summarize_router)
```

---

## 四、前端设计

### 4.1 新增依赖（已安装）

```json
{
  "marked": "^15.0.0",
  "markmap-lib": "^0.18.0",
  "markmap-view": "^0.18.0"
}
```

### 4.2 新增文件（已实现）

```
frontend/src/
├── api/
│   └── summarize.js       # SSE 流式请求封装（已实现）
└── components/
    └── VideoSummary.vue    # AI 总结面板（4 个 Tab）（已实现）
```

### 4.3 summarize.js — SSE 封装

**核心逻辑**：使用 `fetch + ReadableStream` 手动解析 SSE 协议

```
读取 response.body → 按 \n 分割 → 解析 event: / data: 字段 → 回调分发
```

**两个导出函数**：

| 函数                                                      | 说明                                                           |
| --------------------------------------------------------- | -------------------------------------------------------------- |
| `summarizeVideo(url, lang, callbacks)`                  | 调用 /api/summarize，回调: subtitle/summary/mindmap/done/error |
| `chatWithVideo(url, question, subtitleText, callbacks)` | 调用 /api/chat，回调: answer/done/error                        |

### 4.4 VideoSummary.vue — 组件设计

**Props**：

```ts
{
  videoUrl: string,
  videoTitle: string
}
```

**Emits**：`loading-change`

**4 个 Tab**：

| Tab      | 关键状态                  | 渲染方式                                          |
| -------- | ------------------------- | ------------------------------------------------- |
| 总结摘要 | `summaryText`           | `marked.parse()` → `v-html`，流式追加        |
| 字幕文本 | `subtitleData.segments` | 列表渲染，`max-h-[500px]` 滚动，展开/收起       |
| 思维导图 | `mindmapMarkdown`       | `markmap-lib` 解析 → `markmap-view` 渲染 SVG |
| AI 问答  | `chatMessages[]`        | 对话列表 + 输入框，流式追加                       |

**字幕下载**：前端根据 `segments` 数据生成 SRT/VTT/TXT 格式文本，通过 Blob 下载

**思维导图导出**：

- PNG：克隆 SVG → 替换 foreignObject 为 text → Canvas 绘制 → toBlob 下载
- SVG：克隆 SVG → 序列化 → Blob 下载

**思维导图全屏**：使用 `Element.requestFullscreen()` API

### 4.5 VideoResult.vue 修改（已实现）

右侧占位区域替换为 VideoSummary 组件，解析成功后自动触发 AI 总结：

```vue
<VideoSummary
  v-if="videoData"
  :video-url="currentUrl"
  :video-title="videoData.title"
  @loading-change="..."
/>
```

### 4.6 App.vue 修改

无需额外修改，VideoResult 内部管理 VideoSummary 状态。

---

## 五、开发步骤（全部已完成）

### 步骤 1 ✅：后端 — 字幕提取模块

**文件**：`backend/summarizer.py`（SubtitleExtractor 类）

**内容**：

- `extract(url)` — 主入口
- `_extract_bilibili(url)` — B站 CC 字幕 API
- `_get_video_info(url)` — yt-dlp 提取
- `_pick_best_subtitle(manual, auto)` — 优先级选择
- `_download_and_parse(url, lang, type)` — 下载+解析 VTT
- `_parse_vtt(filepath)` — VTT 解析
- `_parse_bvid(url)` — B站 BV 号提取
- `_get_format_url(formats)` — 格式选择
- `_time_to_seconds(str)` — 时间转换

**验证**：

```bash
cd backend
python -c "from summarizer import SubtitleExtractor; e=SubtitleExtractor(); r=e.extract('https://www.bilibili.com/video/BV1xx411c7mD'); print(r['has_subtitle'], r['language'], len(r['segments']))"
```

### 步骤 2 ✅：后端 — AI 总结 + SSE API

**文件**：

- `backend/summarizer.py`（追加 VideoSummarizer 类）
- `backend/api_summarize.py`（路由）
- `backend/main.py`（注册路由）

**VideoSummarizer 内容**：

- `__init__()` — DeepSeek 客户端初始化
- `summarize_stream(text, lang)` — 流式总结
- `generate_mindmap(text, lang)` — 思维导图
- `chat_stream(text, question)` — 流式问答
- `_build_summary_prompt(text, lang)` — 总结 Prompt
- `_build_mindmap_prompt(text, lang)` — 思维导图 Prompt
- `_build_chat_prompt(text, question)` — 问答 Prompt

**api_summarize.py 内容**：

- `POST /api/summarize` — SSE 流式总结
- `POST /api/chat` — SSE 流式问答

**验证**：

```bash
curl -X POST http://127.0.0.1:5000/api/summarize \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.bilibili.com/video/BV1xx411c7mD","language":"zh"}'
```

### 步骤 3 ✅：前端 — VideoSummary 组件

**文件**：

- `frontend/src/api/summarize.js`
- `frontend/src/components/VideoSummary.vue`

**安装依赖**：

```bash
cd frontend
npm install marked markmap-lib markmap-view
```

**VideoSummary.vue 核心逻辑**：

1. 组件挂载后调用 `summarizeVideo(url, 'zh', callbacks)`
2. `subtitle` 回调 → 更新字幕数据
3. `summary` 回调 → 追加文本 + 渲染 Markdown
4. `mindmap` 回调 → 渲染思维导图 SVG
5. `done` 回调 → 停止加载动画
6. `error` 回调 → 显示错误

**验证**：`npm run dev`，访问页面，确认组件独立渲染正常

### 步骤 4 ✅：前端 — 集成到现有页面

**修改文件**：

- `VideoResult.vue` — 右侧占位替换为 VideoSummary
- 无需修改 App.vue

**VideoResult.vue 改动**：

- 右侧 `card` 占位区域 → `<VideoSummary :video-url="videoUrl" :video-title="video.title" />`
- 传递 `videoUrl`（来自 props.videoUrl）

**验证**：完整流程 — 输入 URL → 解析 → 显示 VideoResult + VideoSummary → AI 总结自动开始

### 步骤 5 ✅：优化完善

- 错误处理：无字幕提示、API Key 未设置提示、网络异常重试
- 加载状态：提取字幕中 / AI 生成中 / 思维导图生成中 三种状态
- FeatureSection 更新：AI 总结功能卡片状态从「规划中」改为「已上线」
- 样式微调：prose 排版、滚动条美化、移动端适配

---

## 六、环境变量

```bash
# .env
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
```

---

## 七、注意事项

1. **字幕提取是同步阻塞操作**（yt-dlp + HTTP 请求），后端使用 `run_in_executor` 放到线程池执行
2. **DeepSeek API 超时**：单次总结约 10-30 秒，前端需显示进度
3. **字幕文本截断**：超长视频字幕可能超过 15000 字符，截断后需在 Prompt 中说明
4. **B站字幕 URL 协议**：API 返回 `//` 开头，需补 `https:`；`http://` 需升级为 `https://`
5. **思维导图渲染时机**：需 `await nextTick()` 确保 SVG 容器已挂载
