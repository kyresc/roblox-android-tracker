import os
import re
from datetime import datetime, timezone
import requests
from google_play_scraper import app

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]

# Your exact Role IDs
ANDROID_ROLE_ID = "1585164846645641296"
SOLARA_ROLE_ID = "1585542003096158381"

# Official icons for custom bot avatars & embed thumbnails
ROBLOX_ICON = "https://wikimedia.org"
SOLARA_ICON = "https://getsolara.dev"

# ==========================================
# 1. ROBLOX ANDROID TRACKER (BLUE EMBED)
# ==========================================
ANDROID_FILE = "last_android_version.txt"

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
        url = "https://" + "apkpure.com"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(url, headers=headers, timeout=15)
        match = re.search(r'"versionName"\s*:\s*"([0-9]+\.[0-9]+\.[0-9]+)"', resp.text)
        if not match:
            match = re.search(r'Version:\s*([0-9]+\.[0-9]+\.[0-9]+)', resp.text)
        if match:
            return match.group(1), "APKPure"
    except Exception as e:
        print(f"APKPure fallback failed: {e}")
    return None, None

android_ver, android_src = get_google_play_version()
if not android_ver:
    android_ver, android_src = get_apkpure_version()

last_android = ""
if os.path.exists(ANDROID_FILE):
    with open(ANDROID_FILE, "r") as f:
        last_android = f.read().strip()

if android_ver and android_ver != last_android:
    with open(ANDROID_FILE, "w") as f:
        f.write(android_ver)
    if last_android != "":
        play_url = "https://google.com"
        requests.post(WEBHOOK_URL, json={
            "username": "Roblox Android",
            "avatar_url": ROBLOX_ICON,
            "content": f"<@&{ANDROID_ROLE_ID}>",
            "embeds": [{
                "title": "📱 New Roblox Android Update Detected!",
                "url": play_url,
                "color": 3447003,  # Crisp Blue
                "thumbnail": {"url": ROBLOX_ICON},
                "fields": [
                    {"name": "New Version", "value": f"`{android_ver}`", "inline": True},
                    {"name": "Source", "value": android_src, "inline": True},
                    {"name": "Update Link", "value": f"[Open Google Play Store]({play_url})", "inline": False}
                ],
                "footer": {"text": "Roblox Updates • Automated Cloud Tracker"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }, timeout=10)

# ==========================================
# 2. SOLARA EXECUTOR TRACKER (GREEN / RED)
# ==========================================
SOLARA_FILE = "last_solara_status.txt"

def get_solara_status():
    try:
        weao_url = "https://" + "whatexpsare.online/api/status/exploits/solara"
        headers = {"User-Agent": "WEAO-3PService"}
        data = requests.get(weao_url, headers=headers, timeout=15).json()
        version = data.get("version", "Unknown")
        is_updated = data.get("updateStatus", False)
        rbx_ver = data.get("rbxversion", "Unknown")
        status_text = "WORKING / UPDATED" if is_updated else "PATCHED / DOWN"
        return f"{version} | {status_text} | {rbx_ver}", version, status_text, rbx_ver, is_updated
    except Exception as e:
        print(f"WEAO Solara check failed: {e}")

    try:
        sb_url = "https://" + "scriptblox.com"
        resp = requests.get(sb_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        ver_match = re.search(r'\b(0\.[0-9]+\.[0-9]+[a-z]?)\b', resp.text)
        rbx_match = re.search(r'(version-[a-f0-9]{16})', resp.text)
        if ver_match:
            version = ver_match.group(1)
            rbx_ver = rbx_match.group(1) if rbx_match else "Unknown"
            return f"{version} | LISTED | {rbx_ver}", version, "UPDATED", rbx_ver, True
    except Exception as e:
        print(f"ScriptBlox fallback failed: {e}")

    return None, None, None, None, False

solara_state, solara_ver, solara_status, target_rbx, is_working = get_solara_status()
print(f"Solara State: {solara_state}")

last_solara = ""
if os.path.exists(SOLARA_FILE):
    with open(SOLARA_FILE, "r") as f:
        last_solara = f.read().strip()

if solara_state and solara_state != last_solara:
    with open(SOLARA_FILE, "w") as f:
        f.write(solara_state)
    if last_solara != "":
        # Bright Green (3066993) if working, Bright Red (15158332) if patched/down
        embed_color = 3066993 if is_working else 15158332
        status_emoji = "🟢" if is_working else "🔴"
        solara_site = "https://" + "getsolara.dev"

        requests.post(WEBHOOK_URL, json={
            "username": "Solara Status",
            "avatar_url": SOLARA_ICON,
            "content": f"<@&{SOLARA_ROLE_ID}>",
            "embeds": [{
                "title": f"{status_emoji} Solara Executor Status / Version Change!",
                "url": solara_site,
                "color": embed_color,
                "thumbnail": {"url": SOLARA_ICON},
                "fields": [
                    {"name": "Solara Version", "value": f"`{solara_ver}`", "inline": True},
                    {"name": "Status", "value": f"**{solara_status}**", "inline": True},
                    {"name": "Supported Roblox Build", "value": f"`{target_rbx}`", "inline": False}
                ],
                "footer": {"text": "Roblox Updates • Official Domain: getsolara.dev"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }, timeout=10)
