import os
from dotenv import load_dotenv
from openai import OpenAI
import time

# Load .env explicitly from backend directory
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(env_path)

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_BASE_URL = os.getenv("LLM_BASE_URL")
LLM_MODEL = os.getenv("LLM_MODEL")

print(f"Loading .env from: {env_path}")
print(f"API Key: {LLM_API_KEY}")
print(f"Base URL: {LLM_BASE_URL}")
print(f"Model: {LLM_MODEL}")

if not LLM_API_KEY:
    print("Error: LLM_API_KEY not found in .env")
    exit(1)

client = OpenAI(
    api_key=LLM_API_KEY,
    base_url=LLM_BASE_URL
)

success_count = 0
total_runs = 10

for i in range(total_runs):
    print(f"\n--- Run {i + 1}/{total_runs} ---")
    try:
        completion = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "user", "content": "你好，给我今日AI新闻"}
            ]
        )
        response = completion.choices[0].message.content
        print(f"Response: {response}")
        if response:
            success_count += 1
    except Exception as e:
        print(f"Exception during chat completion: {e}")

print(f"\nTotal Success: {success_count}/{total_runs}")
