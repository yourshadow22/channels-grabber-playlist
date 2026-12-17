from urllib.parse import parse_qs, urljoin, urlparse
import requests
from bs4 import BeautifulSoup

UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Version/27.0.1"
)


def _stream_id(url: str) -> str | None:
    qs = parse_qs(urlparse(url).query)
    return qs["id"][0].strip() if qs.get("id") else None


def fetch(base_url: str = "https://dlstreams.pk/", source_name: str = "DLStreams") -> list[dict]:
    headers = {
        "User-Agent": UA,
        "Referer": base_url,
        "Origin": "https://dlstreams.pk",
    }
    resp = requests.get(base_url, headers=headers, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    items, seen = [], set()

    for link in soup.select("a[href]"):
        href = (link.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:")):
            continue
        full_url = urljoin(resp.url, href)
        low = full_url.lower()
        if "dlstreams.pk" not in low and not any(
            k in low for k in ("watch.php", "/cast/", "/stream/", "/channel", "/watch")
        ):
            continue
        if full_url.rstrip("/") == base_url.rstrip("/") or full_url in seen:
            continue

        stream_id = _stream_id(full_url)
        raw_text = " ".join(link.get_text(" ", strip=True).split())
        parent = link.find_parent(["div", "li", "article", "tr", "section"])
        img = link.find("img") or (parent.find("img") if parent else None)
        logo = urljoin(resp.url, img["src"].strip()) if (img and img.get("src")) else ""

        if raw_text and raw_text.lower() not in ("watch", "play", "stream", "watch stream"):
            title = raw_text
        elif img and img.get("alt"):
            title = img["alt"].strip()
        elif stream_id:
            title = f"Channel #{stream_id}"
        else:
            title = (
                full_url.rstrip("/").split("/")[-1].replace(".php", "").replace("-", " ").title()
                or "DLStreams"
            )

        group = "Live Streams | Channels" if stream_id else "Live Streams"
        seen.add(full_url)
        items.append({
            "title": title,
            "group": group,
            "logo": logo,
            "url": full_url,
            "source": source_name,
        })

    return items
