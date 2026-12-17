from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Version/27.0.1"
)


def fetch(
    url: str = "https://new.thetvapp.plus/tv-live/",
    source_name: str = "TheTVApp",
) -> list[dict]:
    resp = requests.get(url, headers={"User-Agent": UA, "Referer": url}, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    items, seen = [], set()

    for link in soup.select("a[href]"):
        href = (link.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:")):
            continue
        full_url = urljoin(resp.url, href)
        if not any(k in full_url for k in ("/tv-live", "/channel", "/watch")):
            continue
        if full_url.rstrip("/") == url.rstrip("/") or full_url in seen:
            continue
        title = " ".join(link.get_text(" ", strip=True).split())
        img = link.find("img")
        logo = urljoin(resp.url, img["src"].strip()) if (img and img.get("src")) else ""
        if not title and img and img.get("alt"):
            title = img["alt"].strip()
        if not title:
            continue
        seen.add(full_url)
        items.append({
            "title": title,
            "group": "Live TV Channels",
            "logo": logo,
            "url": full_url,
            "source": source_name,
        })

    return items
