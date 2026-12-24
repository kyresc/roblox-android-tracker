import os
import re
import requests
from google_play_scraper import app

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]
VERSION_FILE = "last_android_version.txt"

def get_google_play_version():
    try:
        result = app("com.roblox.client", lang="en", country="us")
        version = result.get("version")
        if version and version != "Varies with device":
            return version, "Google Play Store"
    except Exception as e:
        print(f"Google Play check failed: {e}")
    return None, None

def get_apkpure_version():
    try:
        url = "https://apkpure.com"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        resp = requests.get(url, headers=headers, timeout=15)
        match = re.search(r'"versionName"\s*:\s*"([0-9]+\.[0-9]+\.[0-9]+)"', resp.text)
        if not match:
            match = re.search(r'Version:\s*([0-9]+\.[0-9]+\.[0-9]+)', resp.text)
        if match:
            return match.group(1), "APKPure"
    except Exception as e:
        print(f"APKPure fallback failed: {e}")
    return None, None

current_version, source = get_google_play_version()
if not current_version:
    current_version, source = get_apkpure_version()

print(f"Detected version: {current_version} via {source}")

last_version = ""
if os.path.exists(VERSION_FILE):
    with open(VERSION_FILE, "r") as f:
        last_version = f.read().strip()

if current_version and current_version != last_version:
    with open(VERSION_FILE, "w") as f:
        f.write(current_version)
    if last_version != "":
        payload = {
            "content": (
                f"@everyone Real Roblox Android Update Detected!\n"
                f"**New Version:** `{current_version}`\n"
                f"**Source:** {source}\n"
                f"**Play Store:** https://google.com"
            )
        }
        requests.post(WEBHOOK_URL, json=payload, timeout=10)
