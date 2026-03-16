from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import json
import datetime
import sys
import asyncio
from typing import List, Optional
from db import supabase

# Set up the event loop policy for Windows
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Import existing modules
from collect import get_trending_projects, ProjectInfo, get_project_details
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

class RegenerateRequest(BaseModel):
    projectName: str

def get_processed_projects_set():
    """Returns a set of processed project names from Supabase"""
    try:
        response = supabase.table("processed_projects").select("project_name").execute()
        return {item["project_name"] for item in response.data}
    except Exception as e:
        print(f"Error fetching processed projects: {e}")
        return set()

def save_processed_project(project_name, project_url):
    """Save processed project to Supabase"""
    try:
        data = {"project_name": project_name, "project_url": project_url}
        supabase.table("processed_projects").upsert(data, on_conflict="project_name").execute()
    except Exception as e:
        print(f"Error saving processed project: {e}")

def save_article_to_db(project_name, content):
    """Save article content to Supabase"""
    try:
        data = {"project_name": project_name, "content": content}
        supabase.table("articles").upsert(data, on_conflict="project_name").execute()
    except Exception as e:
        print(f"Error saving article to DB: {e}")
        raise e

async def perform_generation_logic(project, language, since):
    print(f"🚀 开始处理项目: {project.name}")

    # 1. 截图热榜 (Trending Screenshot)
    trending_url = f"https://github.com/trending/{language}?since={since}"
    trending_screenshot_url = ""
    # simple caching based on filename timestamp could be added, but keeping it simple
    trending_screenshot_path = f"trending_{language}_{since}_{datetime.datetime.now().strftime('%H%M')}.png"
    
    print(f"📸 正在截图热榜页面：{trending_url} ...")
    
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
    save_processed_project(project.name, project.url)
    
    # Save to Supabase
    try:
        save_article_to_db(project.name, article_content)
    except Exception as e:
        print(f"Failed to save article to DB: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save article: {e}")
    
    return article_content

@app.get("/api/trending")
def get_trending(language: str = "", since: str = "daily"):
    projects = get_trending_projects(language, since)
    hasdone = get_processed_projects_set()
    
    results = []
    for p in projects:
        p_dict = p.to_dict()
        p_dict["is_done"] = p.name in hasdone
        results.append(p_dict)
    
    return results

@app.get("/api/generated")
def get_generated_articles():
    try:
        # Order by created_at desc (latest first)
        response = supabase.table("processed_projects").select("project_name, project_url").order("created_at", desc=True).execute()
        
        generated_projects = []
        for item in response.data:
            generated_projects.append({
                "name": item["project_name"],
                "url": item.get("project_url", "")
            })
        return generated_projects
    except Exception as e:
        print(f"Error getting generated articles: {e}")
        return []

@app.post("/api/generate")
async def generate_article(request: GenerateRequest):
    article_content = await perform_generation_logic(request.project, request.language, request.since)
    return {"content": article_content, "project": request.project.name}

@app.post("/api/regenerate")
async def regenerate_article(request: RegenerateRequest):
    project_info = get_project_details(request.projectName)
    if not project_info:
        raise HTTPException(status_code=404, detail="Project details not found")
        
    # Convert ProjectInfo to ProjectModel compatible object or use it directly if fields match
    # ProjectModel expects: name, url, description, stars, language
    # ProjectInfo has: name, url, description, stars, language
    # So we can just use project_info as the project object.
    
    language = project_info.language if project_info.language != "Unknown" else "python"
    # Default since to daily
    since = "daily"
    
    article_content = await perform_generation_logic(project_info, language, since)
    return {"content": article_content, "project": request.projectName}

class ArticleUpdate(BaseModel):
    content: str

@app.put("/api/article/{project_name:path}")
async def update_article(project_name: str, update: ArticleUpdate):
    try:
        save_article_to_db(project_name, update.content)
        return {"message": "文章保存成功", "project": project_name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存文章失败: {str(e)}")

@app.get("/api/article/{project_name:path}")
async def get_article(project_name: str):
    try:
        response = supabase.table("articles").select("content").eq("project_name", project_name).execute()
        if not response.data:
             raise HTTPException(status_code=404, detail="文章未找到")
        
        content = response.data[0]["content"]
        return {"content": content, "project": project_name}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"读取文章失败: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
