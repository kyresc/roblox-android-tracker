import os
import re
from datetime import datetime, timezone
import requests
from google_play_scraper import app

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]

# Your exact Role IDs
ANDROID_ROLE_ID = "1585164846645641296"
SOLARA_ROLE_ID = "1585542003096158381"
XENO_ROLE_ID = "1587460176905109574"  # <-- Replace with your Xeno Discord Role ID

# Direct raw GitHub URLs (REMOVE SPACES before running)
ROBLOX_ICON = "https://github.com/kyresc/roblox-android-tracker/blob/main/roblox.png?raw=true"
SOLARA_ICON = "https://github.com/kyresc/roblox-android-tracker/blob/main/solara.png?raw=true"
XENO_ICON = "https://github.com/kyresc/roblox-android-tracker/blob/main/xeno.png?raw=true"

# ==========================================
# HELPER: WEAO EXECUTOR STATUS CHECKER
# ==========================================
def get_weao_status(exploit_slug):
    try:
        # REMOVE SPACES in the URL below before running
        weao_url = f"https://whatexpsare.online/api/status/exploits/{exploit_slug}"
        headers = {"User-Agent": "WEAO-3PService"}
        data = requests.get(weao_url, headers=headers, timeout=15).json()
        
        version = data.get("version", "Unknown")
        is_updated = data.get("updateStatus", False)
        rbx_ver = data.get("rbxversion", "Unknown")
        status_text = "WORKING / UPDATED" if is_updated else "PATCHED / DOWN"
        
        return f"{version} | {status_text} | {rbx_ver}", version, status_text, rbx_ver, is_updated
    except Exception as e:
        print(f"WEAO check failed for {exploit_slug}: {e}")
        return None, None, None, None, False

# ==========================================
# 1. ROBLOX ANDROID TRACKER (GREEN TEXT)
# ==========================================
ANDROID_FILE = "last_android_version.txt"

def get_uptodown_version():
    try:
        # REMOVE SPACES in the URL below before running
        url = "https://roblox.en.uptodown.com/android"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(url, headers=headers, timeout=15)
        match = re.search(r'class="version">([0-9]+\.[0-9]+\.[0-9]+)</div>', resp.text)
        if not match:
            match = re.search(r'\b(2\.[0-9]{3}\.[0-9]{3,4})\b', resp.text)
        if match:
            return match.group(1), "Uptodown"
    except Exception as e:
        print(f"Uptodown check failed: {e}")
    return None, None

def get_aptoide_version():
    try:
        # REMOVE SPACES in the URL below before running
        url = "https://roblox-game.en.aptoide.com/app"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(url, headers=headers, timeout=15)
        match = re.search(r'\b(2\.[0-9]{3}\.[0-9]{3,4})\b', resp.text)
        if match:
            return match.group(1), "Aptoide"
    except Exception as e:
        print(f"Aptoide fallback failed: {e}")
    return None, None

def get_google_play_version():
    try:
        result = app("com.roblox.client", lang="en", country="us")
        version = result.get("version")
        if version and version != "Varies with device":
            return version, "Google Play Store"
    except Exception as e:
        print(f"Google Play fallback failed: {e}")
    return None, None

android_ver, android_src = get_uptodown_version()
if not android_ver:
    android_ver, android_src = get_aptoide_version()
if not android_ver:
    android_ver, android_src = get_google_play_version()

print(f"Android Version Detected: {android_ver} (Source: {android_src})")

last_android = ""
if os.path.exists(ANDROID_FILE):
    with open(ANDROID_FILE, "r") as f:
        last_android = f.read().strip()

if android_ver and android_ver != last_android:
    with open(ANDROID_FILE, "w") as f:
        f.write(android_ver)
    if last_android != "":
        # \u001b[1;32m = Bold Green ANSI text
        green_ver = f"```ansi\n\u001b[1;32m{android_ver}\u001b[0m\n```"
        green_src = f"```ansi\n\u001b[1;32m{android_src}\u001b[0m\n```"

        requests.post(WEBHOOK_URL, json={
            "username": "Roblox Android",
            "avatar_url": ROBLOX_ICON,
            "content": f"<@&{ANDROID_ROLE_ID}>",
            "embeds": [{
                "title": "📱 New Roblox Android Update Detected!",
                "color": 3066993,
                "thumbnail": {"url": ROBLOX_ICON},
                "fields": [
                    {"name": "New Version", "value": green_ver, "inline": True},
                    {"name": "Source", "value": green_src, "inline": True}
                ],
                "footer": {"text": "Roblox Updates • Automated Cloud Tracker"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }, timeout=10)

# ==========================================
# 2. SOLARA EXECUTOR TRACKER (PURPLE TEXT)
# ==========================================
SOLARA_FILE = "last_solara_status.txt"

solara_state, solara_ver, solara_status, solara_rbx, solara_working = get_weao_status("solara")
print(f"Solara State: {solara_state}")

last_solara = ""
if os.path.exists(SOLARA_FILE):
    with open(SOLARA_FILE, "r") as f:
        last_solara = f.read().strip()

if solara_state and solara_state != last_solara:
    with open(SOLARA_FILE, "w") as f:
        f.write(solara_state)
    if last_solara != "":
        embed_color = 10181046 if solara_working else 15158332
        status_emoji = "🟣" if solara_working else "🔴"
        # \u001b[1;35m = Bold Purple/Magenta ANSI text (Red \u001b[1;31m if down)
        ansi_code = "\u001b[1;35m" if solara_working else "\u001b[1;31m"

        purple_ver = f"```ansi\n{ansi_code}{solara_ver}\u001b[0m\n```"
        purple_status = f"```ansi\n{ansi_code}{solara_status}\u001b[0m\n```"
        purple_rbx = f"```ansi\n{ansi_code}{solara_rbx}\u001b[0m\n```"

        requests.post(WEBHOOK_URL, json={
            "username": "Solara Status",
            "avatar_url": SOLARA_ICON,
            "content": f"<@&{SOLARA_ROLE_ID}>",
            "embeds": [{
                "title": f"{status_emoji} Solara Executor Status / Version Change!",
                "description": "Official Site: https://getsolara.dev",  # <-- REMOVE SPACE
                "color": embed_color,
                "thumbnail": {"url": SOLARA_ICON},
                "fields": [
                    {"name": "Solara Version", "value": purple_ver, "inline": True},
                    {"name": "Status", "value": purple_status, "inline": True},
                    {"name": "Supported Roblox Build", "value": purple_rbx, "inline": False}
                ],
                "footer": {"text": "Roblox Updates • Official Domain: getsolara.dev"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }, timeout=10)

# ==========================================
# 3. XENO EXECUTOR TRACKER (WHITE TEXT)
# ==========================================
XENO_FILE = "last_xeno_status.txt"

xeno_state, xeno_ver, xeno_status, xeno_rbx, xeno_working = get_weao_status("xeno")
print(f"Xeno State: {xeno_state}")

last_xeno = ""
if os.path.exists(XENO_FILE):
    with open(XENO_FILE, "r") as f:
        last_xeno = f.read().strip()

if xeno_state and xeno_state != last_xeno:
    with open(XENO_FILE, "w") as f:
        f.write(xeno_state)
    if last_xeno != "":
        embed_color = 9807270 if xeno_working else 15158332
        status_emoji = "⚪" if xeno_working else "🔴"
        # \u001b[1;37m = Bold White ANSI text (Red \u001b[1;31m if down)
        ansi_code = "\u001b[1;37m" if xeno_working else "\u001b[1;31m"

        white_ver = f"```ansi\n{ansi_code}{xeno_ver}\u001b[0m\n```"
        white_status = f"```ansi\n{ansi_code}{xeno_status}\u001b[0m\n```"
        white_rbx = f"```ansi\n{ansi_code}{xeno_rbx}\u001b[0m\n```"

        requests.post(WEBHOOK_URL, json={
            "username": "Xeno Status",
            "avatar_url": XENO_ICON,
            "content": f"<@&{XENO_ROLE_ID}>",
            "embeds": [{
                "title": f"{status_emoji} Xeno Executor Status / Version Change!",
                "description": "Official Site: https://xeno.onl",  # <-- REMOVE SPACE
                "color": embed_color,
                "thumbnail": {"url": XENO_ICON},
                "fields": [
                    {"name": "Xeno Version", "value": white_ver, "inline": True},
                    {"name": "Status", "value": white_status, "inline": True},
                    {"name": "Supported Roblox Build", "value": white_rbx, "inline": False}
                ],
                "footer": {"text": "Roblox Updates • Official Domain: xeno.onl"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }, timeout=10)
