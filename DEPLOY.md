# 部署指南

本指南介绍如何在服务器上部署 GithubArticleWeb 项目。

## 环境要求

- **操作系统**: Linux (推荐 Ubuntu 20.04/22.04) 或 Windows Server
- **Python**: 3.8+
- **Node.js**: 18+
- **Git**

## 目录结构

假设代码克隆到 `/var/www/GithubArticleWeb` (Linux) 或 `C:\GithubArticleWeb` (Windows)。

---

## 1. 后端部署 (Backend)

### 1.1 安装依赖

进入后端目录并创建虚拟环境：

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Linux/macOS)
source venv/bin/activate
# 激活虚拟环境 (Windows)
# venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器驱动
playwright install chromium
```

### 1.2 配置环境变量

复制示例配置文件并修改：

```bash
cp .env.example .env
# 编辑 .env 文件，填入必要的 API Key (如 OpenAI Key)
nano .env
```

### 1.3 启动后端

**开发/测试模式 (直接启动):**

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

**生产模式 (建议使用 Systemd + Gunicorn/Uvicorn):**

如果使用 Systemd 管理服务 (Linux):

创建文件 `/etc/systemd/system/github-article-backend.service`:

```ini
[Unit]
Description=GithubArticleWeb Backend
After=network.target

[Service]
User=root
WorkingDirectory=/var/www/GithubArticleWeb/backend
Environment="PATH=/var/www/GithubArticleWeb/backend/venv/bin"
ExecStart=/var/www/GithubArticleWeb/backend/venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000 --workers 4

[Install]
WantedBy=multi-user.target
```

然后启动服务：
```bash
sudo systemctl enable github-article-backend
sudo systemctl start github-article-backend
```

---

## 2. 前端部署 (Frontend)

### 2.1 安装依赖与构建

进入前端目录：

```bash
cd frontend

# 安装依赖
npm install

# 构建生产环境代码
npm run build
```

构建完成后，会在 `frontend/dist` 目录下生成静态文件。

### 2.2 部署静态文件

**开发模式 (直接启动):**

```bash
npm run dev -- --host
```

**生产模式 (使用 Nginx):**

安装 Nginx:
```bash
sudo apt update
sudo apt install nginx
```

配置 Nginx (`/etc/nginx/sites-available/github-article-web`):

```nginx
server {
    listen 80;
    server_name your_domain.com;  # 替换为你的域名或 IP

    # 前端静态文件
    location / {
        root /var/www/GithubArticleWeb/frontend/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    # 后端 API 反向代理
    location /api {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
    
    # Swagger 文档 (可选)
    location /docs {
        proxy_pass http://127.0.0.1:8000/docs;
    }
    
    location /openapi.json {
        proxy_pass http://127.0.0.1:8000/openapi.json;
    }
}
```

启用配置并重启 Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/github-article-web /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 3. 常见问题

1.  **CORS 错误**: 如果在生产环境中前端访问后端出现跨域问题，请检查 `backend/main.py` 中的 `CORSMiddleware` 配置，确保 `allow_origins` 包含了你的前端域名。
2.  **Playwright 报错**: 确保服务器安装了必要的系统依赖。在 Ubuntu 上可能需要运行 `playwright install-deps`。
