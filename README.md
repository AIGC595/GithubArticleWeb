# Github Article Generator Web

这是一个基于 Vue 3 和 FastAPI 的全栈应用，用于自动生成 GitHub 开源项目的公众号推文。

## ✨ 功能特点

- **实时热榜**：查看 GitHub Trending (支持多种语言和周期)。
- **一键生成**：
  - 自动截图 GitHub 热榜页面。
  - 自动截图项目主页。
  - 抓取项目 README。
  - 调用 AI (通义千问) 生成幽默风趣的推文。
- **预览与导出**：支持 Markdown 预览和一键复制。
- **苹果极简风**：采用 Apple 风格的 UI 设计。

## 🚀 快速开始

### 1. 环境准备

确保你已安装：
- Node.js (v18+)
- Python (v3.10+)

### 2. 后端设置 (Backend)

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 安装浏览器内核 (用于截图) - **重要：如果首次运行报错，请手动执行此命令**
playwright install chromium

# 配置环境变量 (可选，默认有内置 Key)
cp .env.example .env
# 编辑 .env 文件填入你的 LLM_API_KEY 和 GITHUB_TOKEN
```

启动后端：
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. 前端设置 (Frontend)

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问 http://localhost:5173 即可使用。

## 💡 使用指南

1.  **浏览项目**：打开网页后，你会看到当前的 GitHub Python 日榜。你可以通过顶部的下拉菜单切换语言（如 JavaScript, Go）或时间周期（如 Weekly）。
2.  **生成文章**：点击感兴趣项目卡片下方的黑色 **"Generate Article"** 按钮。
    - 系统会开始后台处理（截图、爬取、AI 生成），这通常需要 30-60 秒，请耐心等待。
    - 按钮会显示 "Generating..." 状态。
3.  **查看结果**：生成完成后，会弹出文章预览窗口。
4.  **复制内容**：点击 **"Copy Markdown"** 按钮，将内容复制到剪贴板，然后粘贴到你的公众号编辑器或 Notion 中。

## ⚠️ 常见问题

- **截图失败**：请确保后端终端已执行 `playwright install chromium`。
- **生成失败**：检查后端控制台日志。通常是网络问题导致无法访问 GitHub，或者 LLM Key 额度耗尽。
- **图片无法显示**：默认使用 GitHub 图床上传图片，需要配置 `.env` 中的 `GITHUB_TOKEN` 才能成功上传并获得外链。如果没有 Token，文章中会显示本地路径占位符。

## 🛠️ 技术栈

- **Frontend**: Vue 3, Tailwind CSS v4, Axios
- **Backend**: FastAPI, Playwright, BeautifulSoup4, OpenAI SDK
