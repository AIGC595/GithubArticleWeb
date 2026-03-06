from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import json
import datetime
import sys
import asyncio
from typing import List, Optional

# Set up the event loop policy for Windows
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Import existing modules
from collect import get_trending_projects, ProjectInfo
from fetch_readme import get_readme
from analysis_readme import analyze_project
from screenshot import run_screenshot, take_screenshot_async
from upload_image import upload_image_to_github

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

HASDONE_FILE = "hasdone.txt"

class ProjectModel(BaseModel):
    name: str
    url: str
    description: str
    stars: str
    language: str

class GenerateRequest(BaseModel):
    project: ProjectModel
    language: str = "python"
    since: str = "daily"

def load_hasdone_projects():
    """读取已处理过的项目列表"""
    hasdone = set()
    if os.path.exists(HASDONE_FILE):
        with open(HASDONE_FILE, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if parts:
                    hasdone.add(parts[0]) 
    return hasdone

def save_to_hasdone(project_name, project_url):
    """将项目写入 hasdone.txt"""
    with open(HASDONE_FILE, "a", encoding="utf-8") as f:
        f.write(f"{project_name} {project_url}\n")

@app.get("/api/trending")
def get_trending(language: str = "", since: str = "daily"):
    projects = get_trending_projects(language, since)
    hasdone = load_hasdone_projects()
    
    results = []
    for p in projects:
        p_dict = p.to_dict()
        p_dict["is_done"] = p.name in hasdone
        results.append(p_dict)
    
    return results

@app.get("/api/generated")
def get_generated_articles():
    generated_projects = []
    if os.path.exists(HASDONE_FILE):
        with open(HASDONE_FILE, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 2:
                    generated_projects.append({
                        "name": parts[0],
                        "url": parts[1]
                    })
                elif len(parts) == 1:
                     generated_projects.append({
                        "name": parts[0],
                        "url": ""
                    })
    # Return latest first
    return generated_projects[::-1]

@app.post("/api/generate")
async def generate_article(request: GenerateRequest):
    project = request.project
    language = request.language
    since = request.since
    
    print(f"🚀 开始处理项目: {project.name}")

    # 1. 截图热榜 (Trending Screenshot)
    # Note: In the original script, this is done once per run. 
    # Here we might do it every time or check if we have a fresh one.
    # For simplicity, we'll do it every time or maybe skip if it takes too long.
    # Let's do it as requested.
    
    trending_url = f"https://github.com/trending/{language}?since={since}"
    trending_screenshot_url = ""
    # simple caching based on filename timestamp could be added, but keeping it simple
    trending_screenshot_path = f"trending_{language}_{since}_{datetime.datetime.now().strftime('%H%M')}.png"
    
    print(f"📸 正在截图热榜页面：{trending_url} ...")
    
    # Use asyncio.to_thread to run screenshot in a separate thread
    # This avoids event loop conflicts on Windows (Playwright requires ProactorEventLoop)
    if await asyncio.to_thread(run_screenshot, trending_url, trending_screenshot_path):
         print(f"✅ 热榜截图成功")
         t_img_url = upload_image_to_github(trending_screenshot_path, os.path.basename(trending_screenshot_path))
         if t_img_url:
             trending_screenshot_url = t_img_url
             try:
                os.remove(trending_screenshot_path)
             except:
                pass
         else:
             trending_screenshot_url = "Failed to upload" # Or handle local path
    else:
        print(f"❌ 热榜截图失败")

    # 2. 获取 README
    readme_content = get_readme(project.name, max_length=50000, save_flag=False)
    if not readme_content:
        raise HTTPException(status_code=400, detail="无法获取 README")

    # 3. 截图项目 (Project Screenshot)
    screenshot_url = ""
    print(f"📸 正在截图项目：{project.name} ...")
    safe_name = project.name.replace("/", "_")
    screenshot_path = f"{safe_name}_screenshot.png"

    if await asyncio.to_thread(run_screenshot, project.url, screenshot_path):
        print(f"✅ 项目截图成功")
        image_url = upload_image_to_github(screenshot_path, os.path.basename(screenshot_path))
        if image_url:
            screenshot_url = image_url
            try:
                os.remove(screenshot_path)
            except:
                pass
        else:
            screenshot_url = "Failed to upload"
    else:
        print(f"❌ 项目截图失败")

    # 4. AI 生成文章
    print(f"🧠 AI 正在生成文章...")
    article_content = analyze_project(
        project.name, 
        readme_content, 
        prompt_file='./Prompt_Article.txt', 
        is_json=False,
        project_info=project
    )

    if not article_content:
        raise HTTPException(status_code=500, detail="文章生成失败")

    # 5. 替换占位符
    if trending_screenshot_url and trending_screenshot_url.startswith("http"):
        trend_md = f"![热榜截图]({trending_screenshot_url})"
        if "(这里放热榜截图)" in article_content:
            article_content = article_content.replace("(这里放热榜截图)", trend_md)
        else:
            article_content += f"\n\n{trend_md}"
            
    if screenshot_url and screenshot_url.startswith("http"):
        img_markdown = f"![{project.name}]({screenshot_url})"
        if "(这里放项目截图)" in article_content:
            article_content = article_content.replace("(这里放项目截图)", img_markdown)
        else:
            article_content = f"{img_markdown}\n\n{article_content}"

    # 6. 保存并记录
    # save_to_hasdone(project.name, project.url) # Move to separate endpoint or do it here?
    # Let's do it here
    save_to_hasdone(project.name, project.url)
    
    # Save local file as backup
    try:
        os.makedirs("articles", exist_ok=True)
        with open(f"articles/{safe_name}.md", "w", encoding="utf-8") as f:
            f.write(article_content)
    except Exception as e:
        print(f"Failed to save local file: {e}")

    return {"content": article_content, "project": project.name}

class ArticleUpdate(BaseModel):
    content: str

@app.put("/api/article/{project_name:path}")
async def update_article(project_name: str, update: ArticleUpdate):
    safe_name = project_name.replace("/", "_")
    # Ensure articles directory exists
    os.makedirs("articles", exist_ok=True)
    file_path = f"articles/{safe_name}.md"
    
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(update.content)
        return {"message": "文章保存成功", "project": project_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存文章失败: {str(e)}")

@app.get("/api/article/{project_name:path}")
async def get_article(project_name: str):
    safe_name = project_name.replace("/", "_")
    file_path = f"articles/{safe_name}.md"
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文章未找到")
        
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        return {"content": content, "project": project_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取文章失败: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
