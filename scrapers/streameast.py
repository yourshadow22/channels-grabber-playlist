from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Version/27.0.1"
)


def fetch(base_url: str = "https://streameast.cool/", source_name: str = "StreamEast") -> list[dict]:
    resp = requests.get(base_url, headers={"User-Agent": UA, "Referer": base_url}, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    items, seen = [], set()

    for link in soup.select("a[href]"):
        href = (link.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:")):
            continue
        full_url = urljoin(resp.url, href)
        if any(skip in full_url.lower() for skip in ("/cdn-cgi", "twitter.com", "t.me", "discord", "dmca")):
            continue
        title = " ".join(link.get_text(" ", strip=True).split())
        if len(title) < 3 or full_url in seen:
            continue
        parent = link.find_parent(["section", "article", "div", "li"])
        img = link.find("img") or (parent.find("img") if parent else None)
        logo = urljoin(resp.url, img["src"].strip()) if (img and img.get("src")) else ""
        seen.add(full_url)
        items.append({
            "title": title,
            "group": "Live Events",
            "logo": logo,
            "url": full_url,
            "source": source_name,
        })

    return items
