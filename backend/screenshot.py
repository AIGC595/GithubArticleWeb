import asyncio
from playwright.async_api import async_playwright
import os
import sys

async def take_screenshot_async(url, save_path):
    """
    Takes a screenshot of the given URL and saves it to the specified path.
    """
    async with async_playwright() as p:
        try:
            browser = await p.chromium.launch()
            page = await browser.new_page()
            try:
                # Set viewport size for better screenshots
                await page.set_viewport_size({"width": 1280, "height": 720})
                
                print(f"Navigating to {url}...")
                await page.goto(url, timeout=60000, wait_until='domcontentloaded') 
                
                # Wait for network idle to ensure page is loaded, but with a timeout
                try:
                    await page.wait_for_load_state("networkidle", timeout=5000)
                except:
                    pass

                print(f"Taking screenshot to {save_path}...")
                await page.screenshot(path=save_path, full_page=False)
                print(f"Screenshot saved successfully.")
                await browser.close()
                return True
            except Exception as e:
                print(f"Error taking screenshot of {url}: {e}")
                await browser.close()
                return False
        except Exception as e:
            print(f"Error launching browser: {e}")
            return False

def run_screenshot(url, save_path):
    """
    Wrapper to run the async screenshot function synchronously.
    Uses ProactorEventLoop on Windows for Playwright compatibility.
    """
    try:
        if sys.platform.startswith("win"):
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        return asyncio.run(take_screenshot_async(url, save_path))
    except Exception as e:
        print(f"Error running screenshot async task: {e}")
        return False
