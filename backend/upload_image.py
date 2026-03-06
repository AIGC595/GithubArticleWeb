import os
import base64
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def upload_image_to_github(file_path, file_name):
    """
    Uploads an image file to a GitHub repository.
    
    Args:
        file_path (str): The local path to the image file.
        file_name (str): The name of the file to be saved in the repository.
        
    Returns:
        str: The URL of the uploaded image if successful, None otherwise.
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        print("❌ Error: GITHUB_TOKEN not found in environment variables.")
        return None

    repo_owner = "Want595"
    repo_name = "MarkdownImage"
    branch = "main" # Default branch, usually 'main' or 'master'
    
    api_url = f"https://api.github.com/repos/{repo_owner}/{repo_name}/contents/{file_name}"
    
    try:
        with open(file_path, "rb") as image_file:
            content = base64.b64encode(image_file.read()).decode("utf-8")
    except FileNotFoundError:
        print(f"❌ Error: File not found at {file_path}")
        return None

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }

    # Check if file exists to get SHA (for update) - though we usually want unique names
    # For now, let's assume unique names or overwrite
    # To overwrite, we need the SHA of the existing file.
    
    # First, try to get the file to see if it exists
    sha = None
    try:
        get_response = requests.get(api_url, headers=headers)
        if get_response.status_code == 200:
            sha = get_response.json().get("sha")
            print(f"ℹ️ File {file_name} already exists, updating...")
    except Exception as e:
        pass

    data = {
        "message": f"Upload screenshot {file_name}",
        "content": content,
        "branch": branch
    }
    
    if sha:
        data["sha"] = sha

    try:
        response = requests.put(api_url, headers=headers, json=data)
        
        if response.status_code in [200, 201]:
            print(f"✅ Image uploaded successfully: {file_name}")
            # Construct the raw URL
            # Note: response.json()['content']['download_url'] is also available but raw.githubusercontent is often better for embedding
            return f"https://raw.githubusercontent.com/{repo_owner}/{repo_name}/{branch}/{file_name}"
        else:
            print(f"❌ Failed to upload image: {response.status_code} {response.text}")
            return None
    except Exception as e:
        print(f"❌ Error during upload: {e}")
        return None
