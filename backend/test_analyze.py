
import os
import sys
from analysis_readme import analyze_project, LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, client

print(f"Current working directory: {os.getcwd()}")
print(f"API Key: {LLM_API_KEY}")
print(f"Base URL: {LLM_BASE_URL}")
print(f"Model: {LLM_MODEL}")

if client is None:
    print("Client is None!")
else:
    print("Client initialized.")

readme_content = "# Test Project\nThis is a test project."
try:
    result = analyze_project("Test Project", readme_content, prompt_file='./Prompt_Article.txt', is_json=False)
    if result:
        print("Success! Result length:", len(result))
    else:
        print("Result is None")
except Exception as e:
    print(f"Exception during analyze_project: {e}")
