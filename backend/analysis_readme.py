from openai import OpenAI
import json
import os
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv('.env')

# LLM 设置
LLM_API_KEY = os.getenv("LLM_API_KEY", "ms-f7e067a7-a0fe-4a3a-8eb2-5b03c1a1a3fd")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api-inference.modelscope.cn/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "Qwen/Qwen3-235B-A22B-Instruct-2507")

# GitHub 设置
# GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

# 检查必要配置
# if not LLM_API_KEY:
#     raise ValueError("❌ 错误: 未在 .env 文件中找到 LLM_API_KEY，请检查配置！")

# 初始化客户端
try:
    client = OpenAI(
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL
    )
except Exception as e:
    print(f"❌ 错误: 创建model实例失败，有可能是配置错误，请检查配置！{e}")
    client = None


def load_prompt_template(filename):
    """读取 Prompt 模板文件"""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        print(f"❌ 错误：找不到 Prompt 文件 {filename}")
        return None


def analyze_project(project_name, readme_content, prompt_file='./Prompt.txt', is_json=True, project_info=None):
    """
    调用大模型分析 README
    :return: 解析后的字典 (Dict) 或 String 或 None
    """
    if not client:
        return None

    # print(f"🧠 AI 正在分析项目: {project_name} ...")

    template = load_prompt_template(filename=prompt_file)
    if not template:
        return None

    # 填充 Prompt
    prompt = template.replace("{readme_content}", readme_content).replace("{project_name}", project_name)

    # 填充额外信息（如果有）
    stars = "未知"
    language = "未知"
    description = "暂无描述"

    if project_info:
        if isinstance(project_info, dict):
            stars = project_info.get('stars', stars)
            language = project_info.get('language', language)
            description = project_info.get('description', description)
        else:
            # 假设是对象
            stars = getattr(project_info, 'stars', stars)
            language = getattr(project_info, 'language', language)
            description = getattr(project_info, 'description', description)
            
    prompt = prompt.replace("{stars}", str(stars)) \
                   .replace("{language}", str(language)) \
                   .replace("{description}", str(description))

    try:
        if is_json:
            response_format = {"type": "json_object"}
            system_prompt = "你是一个只输出 JSON 格式的开源项目分析助手。"
        else:
            response_format = None
            system_prompt = "你是一个幽默风趣的科技媒体编辑。"

        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,  # 温度高一点，让输出更有创意
            response_format=response_format
        )

        raw_content = response.choices[0].message.content

        if is_json:
            # --- 清洗数据 ---
            # 有时候 AI 会返回 ```json ... ```，我们需要去掉这些 Markdown 标记
            clean_content = raw_content.replace(
                "```json", "").replace("```", "").strip()

            # 解析 JSON 格式的字典
            analysis_result = json.loads(clean_content)

            # 把原始项目名加进去，方便后续使用
            analysis_result["project_name"] = project_name
            return analysis_result
        else:
            return raw_content

    except json.JSONDecodeError:
        print(f"❌ JSON 解析失败，AI 返回的内容不是标准 JSON:\n{raw_content}")
        return None
    except Exception as e:
        print(f"❌ AI 调用失败: {e}")
        return None
