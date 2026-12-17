import re
import requests

UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15"


def fetch(url: str = "https://pastefy.app/ffO3zDQR/raw", source_name: str = "Pastefy") -> list[dict]:
    resp = requests.get(url, headers={"User-Agent": UA}, timeout=15)
    resp.raise_for_status()
    items, meta = [], {}

    for raw in resp.text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("#EXTINF:"):
            group = re.search(r'group-title="([^"]*)"', line)
            logo = re.search(r'tvg-logo="([^"]*)"', line)
            title = line.split(",", 1)[-1].strip() if "," in line else "Untitled"
            meta = {
                "title": title,
                "group": group.group(1) if group else "General",
                "logo": logo.group(1) if logo else "",
                "source": source_name,
            }
        elif not line.startswith("#") and line.startswith("http"):
            items.append({**meta, "url": line})
            meta = {}

    return items
