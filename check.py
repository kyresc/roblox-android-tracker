import os
import re
from datetime import datetime, timezone
import requests
from google_play_scraper import app

WEBHOOK_URL = os.environ["DISCORD_WEBHOOK"]

# Your exact Role IDs
ANDROID_ROLE_ID = "1585164846645641296"
SOLARA_ROLE_ID = "1585542003096158381"
XENO_ROLE_ID = "1587460176905109574"
DELTA_ROLE_ID = "1588021702888267837"

# Direct raw GitHub URLs (REPLACE " . " WITH "." BEFORE RUNNING)
ROBLOX_ICON = "https://github.com/kyresc/roblox-android-tracker/blob/main/roblox.png?raw=true"
SOLARA_ICON = "https://github.com/kyresc/roblox-android-tracker/blob/main/solara.png?raw=true"
XENO_ICON = "https://github.com/kyresc/roblox-android-tracker/blob/main/xeno.png?raw=true"
DELTA_ICON = "https://github.com/kyresc/roblox-android-tracker/blob/main/delta.png?raw=true"

# ==========================================
# HELPER: WEAO EXECUTOR STATUS CHECKER
# ==========================================
def get_weao_status(exploit_slug):
    try:
        # REPLACE " . " WITH "." BEFORE RUNNING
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
        # REPLACE " . " WITH "." BEFORE RUNNING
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
        # REPLACE " . " WITH "." BEFORE RUNNING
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
                "description": "Official Site: https://getsolara.dev",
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
                "description": "Official Site: https://xeno.onl",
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

# ==========================================
# 4. DELTA EXECUTOR TRACKER (DARK BLUE TEXT)
# ==========================================
DELTA_FILE = "last_delta_status.txt"

def get_delta_live_status():
    try:
        # REPLACE " . " WITH "." BEFORE RUNNING
        url = "https://deltaexecuter.com/"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(url, headers=headers, timeout=15)
        match = re.search(r'Updated to\s*(2\.[0-9]{3}\.[0-9]{3,4}(?:-[0-9]+)?)', resp.text, re.IGNORECASE)
        if not match:
            match = re.search(r'\b(2\.[0-9]{3}\.[0-9]{3,4}(?:-[0-9]+)?)\b', resp.text)
        if match:
            ver = match.group(1)
            rbx_build = ver.split("-")[0]
            current_android = android_ver if android_ver else last_android
            is_working = (rbx_build == current_android) if current_android else True
            status_text = "WORKING / UPDATED" if is_working else "PATCHED / DOWN"
            return f"{ver} | {status_text} | {rbx_build}", ver, status_text, rbx_build, is_working
    except Exception as e:
        print(f"Delta status check failed: {e}")
    return None, None, None, None, False

delta_state, delta_ver, delta_status, delta_rbx, delta_working = get_delta_live_status()
print(f"Delta State: {delta_state}")

last_delta = ""
if os.path.exists(DELTA_FILE):
    with open(DELTA_FILE, "r") as f:
        last_delta = f.read().strip()

if delta_state and delta_state != last_delta:
    with open(DELTA_FILE, "w") as f:
        f.write(delta_state)
    if last_delta != "":
        embed_color = 2123412 if delta_working else 15158332
        status_emoji = "🔵" if delta_working else "🔴"
        ansi_code = "\u001b[1;34m" if delta_working else "\u001b[1;31m"

        blue_ver = f"```ansi\n{ansi_code}{delta_ver}\u001b[0m\n```"
        blue_status = f"```ansi\n{ansi_code}{delta_status}\u001b[0m\n```"
        blue_rbx = f"```ansi\n{ansi_code}{delta_rbx}\u001b[0m\n```"

        requests.post(WEBHOOK_URL, json={
            "username": "Delta Status",
            "avatar_url": DELTA_ICON,
            "content": f"<@&{DELTA_ROLE_ID}>",
            "embeds": [{
                "title": f"{status_emoji} Delta Executor Status / Version Change!",
                "description": "Official Site: https://delta.filenetwork.vip/android.html",
                "color": embed_color,
                "thumbnail": {"url": DELTA_ICON},
                "fields": [
                    {"name": "Delta Version", "value": blue_ver, "inline": True},
                    {"name": "Status", "value": blue_status, "inline": True},
                    {"name": "Supported Roblox Build", "value": blue_rbx, "inline": False}
                ],
                "footer": {"text": "Roblox Updates • Official Domain: delta.filenetwork.vip"},
                "timestamp": datetime.now(timezone.utc).isoformat()
            }]
        }, timeout=10)

# ==========================================
# 5. KRSCRIPTS WEBSITE TRACKER (GOOGLE SITES)
# ==========================================
import html
from urllib.parse import unquote

BOT_TOKEN = os.environ.get("DISCORD_BOT_TOKEN")
SCRIPTS_CHANNEL_ID = os.environ.get("SCRIPTS_CHANNEL_ID")
SCRIPT_ROLE_ID = "1588045596407636088"
SITE_URL = "https://sites.google.com/view/krscripts"
K_ICON = "https://github.com/kyresc/roblox-android-tracker/blob/main/k.png?raw=true"
SCRIPTS_FILE = "last_website_script.txt"

def get_latest_site_script():
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        resp = requests.get(SITE_URL, headers=headers, timeout=15)
        print("Site HTTP Status:", resp.status_code)
        
        section = resp.text.split("Recent Scripts", 1)[-1] if "Recent Scripts" in resp.text else resp.text
        
        matches = re.findall(
            r'<a[^>]+href="((?:https://sites\.google\.com)?/view/krscripts/([^"/#?]+))"[^>]*>(.*?)</a>',
            section,
            re.DOTALL
        )
        
        items = []
        target_url = None
        for raw_href, slug, raw_inner in matches:
            if slug.lower() == "home":
                continue
            clean_txt = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', raw_inner))).strip()
            if not clean_txt:
                continue
            full_url = f"https://sites.google.com{raw_href}" if raw_href.startswith("/") else raw_href
            if target_url is None:
                target_url = full_url
            if full_url == target_url:
                items.append(clean_txt)
            else:
                break
                
        if items and target_url:
            game_name = items[0]
            script_desc = items[1] if len(items) > 1 else "New keyless script available!"
            
            lua_code = ""
            yt_link = ""
            try:
                sub_resp = requests.get(target_url, headers=headers, timeout=15)
                
                # 1. Extract Lua loadstring
                embed_match = re.search(r'/copy\?s=([^"\'&\s<>]+)', sub_resp.text)
                if embed_match:
                    raw_s = unquote(embed_match.group(1)).strip()
                    full_s = raw_s if raw_s.startswith("http") else f"https://{raw_s}"
                    lua_code = f'loadstring(game:HttpGet("{full_s}"))()'
                else:
                    block_text = re.sub(r'</(p|div|li|br|h[1-6])>', '\n', sub_resp.text, flags=re.IGNORECASE)
                    plain_sub = html.unescape(re.sub(r'<[^>]+>', '', block_text))
                    code_match = re.search(r'(loadstring\s*\([^\n\r]+)', plain_sub)
                    if code_match:
                        lua_code = code_match.group(1).strip()

                # 2. Extract YouTube Showcase Link from the subpage
                yt_match = re.search(
                    r'(https?://(?:www\.)?(?:youtube\.com/(?:watch\?v=|shorts/|embed/)|youtu\.be/)([a-zA-Z0-9_-]{11}))',
                    sub_resp.text
                )
                if yt_match:
                    yt_id = yt_match.group(2)
                    yt_link = f"https://youtu.be/{yt_id}"

            except Exception as sub_e:
                print(f"Subpage script fetch failed: {sub_e}")
                
            return f"{game_name} | {target_url}", game_name, script_desc, target_url, lua_code, yt_link
        else:
            print("No subpage links matched! Raw matches:", matches[:5])
    except Exception as e:
        print(f"KRscripts check failed: {e}")
    return None, None, None, None, "", ""

site_state, script_title, script_desc, script_link, script_code, yt_url = get_latest_site_script()
print(f"Latest Website Script: {site_state}")
print(f"Extracted Lua Code: {script_code}")
print(f"Extracted YouTube Link: {yt_url}")
print(f"Bot Token Loaded: {bool(BOT_TOKEN)} | Channel ID Loaded: {bool(SCRIPTS_CHANNEL_ID)}")

last_site = ""
if os.path.exists(SCRIPTS_FILE):
    with open(SCRIPTS_FILE, "r", encoding="utf-8") as f:
        last_site = f.read().strip()

if not site_state:
    print("STOPPED: site_state is None.")
elif not BOT_TOKEN or not SCRIPTS_CHANNEL_ID:
    print("STOPPED: Missing DISCORD_BOT_TOKEN or SCRIPTS_CHANNEL_ID in GitHub Secrets!")
elif site_state == last_site:
    print("STOPPED: site_state matches last_website_script.txt (no new script).")
else:
    ticks = chr(96) * 3
    clean_code = script_code.replace("`", "").strip() if script_code else ""
    
    desc_body = f"**Script:** {script_desc}\n\n🔗 **Page Link:**\n{script_link}"
    if yt_url:
        desc_body += f"\n\n🎥 **Showcase:**\n[Watch on YouTube]({yt_url})"
    if clean_code:
        desc_body += f"\n\n📋 **Copy Script:**\n{ticks}lua\n{clean_code}\n{ticks}"

    payload = {
        "content": f"<@&{SCRIPT_ROLE_ID}>",
        "embeds": [{
            "title": f"📜 {script_title}",
            "description": desc_body,
            "color": 1752220,
            "thumbnail": {"url": K_ICON},
            "footer": {"text": "KRscripts • Keyless Roblox Scripts"},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }]
    }

    # Build Action Row Buttons (Copy Script + Optional YouTube Link Button)
    buttons = []
    url_in_code = re.search(r'https?://([^"\']+)', clean_code) if clean_code else None
    if url_in_code:
        short_url = url_in_code.group(1)[:94]
        buttons.append({
            "type": 2,
            "style": 3,
            "label": "Copy Script",
            "emoji": {"name": "📋"},
            "custom_id": f"copy:{short_url}"
        })
    if yt_url:
        buttons.append({
            "type": 2,
            "style": 5,
            "label": "Watch Showcase",
            "emoji": {"name": "▶️"},
            "url": yt_url
        })

    if buttons:
        payload["components"] = [{
            "type": 1,
            "components": buttons
        }]

    api_url = f"https://discord.com/api/v10/channels/{SCRIPTS_CHANNEL_ID}/messages"
    res = requests.post(
        api_url,
        headers={"Authorization": f"Bot {BOT_TOKEN}", "Content-Type": "application/json"},
        json=payload,
        timeout=10
    )
    print("Discord Bot API Status:", res.status_code, res.text)
    if res.status_code in (200, 201):
        with open(SCRIPTS_FILE, "w", encoding="utf-8") as f:
            f.write(site_state)
