"""Fetching pages and checking that quotes really appear in them."""
import asyncio
import ipaddress
import re
import socket
from dataclasses import dataclass, field
from urllib.parse import urldefrag, urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

MAX_BYTES = 3_000_000
MAX_CHARS = 30_000
MIN_CHARS = 200  # less than this is usually a JavaScript shell or a block page
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ResearchReader/1.0)", "Accept": "text/html,text/plain;q=0.9"}
USEFUL_PATHS = ("pricing", "changelog", "release", "customers", "case-stud", "careers", "jobs",
                "about", "product", "features", "enterprise", "docs", "blog", "compare", "integrations")


class FetchError(Exception):
    pass


@dataclass
class Page:
    url: str
    title: str
    text: str
    links: list[str] = field(default_factory=list)


def normalize_url(url: str) -> str:
    url = url.strip()
    if "://" not in url:
        url = "https://" + url
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname or "." not in parts.hostname:
        raise ValueError("Enter a website address like example.com")
    return urldefrag(url)[0]


def source_key(url: str) -> str:
    parts = urlsplit(url)
    query = "?" + parts.query if parts.query else ""
    return domain(url) + parts.path.rstrip("/") + query


def domain(url: str) -> str:
    return (urlsplit(url).hostname or "").lower().removeprefix("www.")


def is_first_party(url: str, target: str) -> bool:
    d, t = domain(url), domain(target)
    return d == t or d.endswith("." + t)


async def _require_public(url: str) -> None:
    """URLs come from models and web pages, so never let one reach the local network."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise FetchError("Unsupported address")
    try:
        infos = await asyncio.get_running_loop().getaddrinfo(parts.hostname, None, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError):
        raise FetchError("Could not find that site")
    if not all(ipaddress.ip_address(info[4][0].split("%")[0]).is_global for info in infos):
        raise FetchError("Address is not on the public internet")


def parse_html(url: str, html: str) -> Page:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else domain(url)
    links = [urldefrag(urljoin(url, a["href"]))[0] for a in soup.find_all("a", href=True)]
    for tag in soup(["script", "style", "noscript", "svg", "template"]):
        tag.decompose()
    text = re.sub(r"\s+", " ", soup.get_text(" ")).strip()
    return Page(url, title[:200], text[:MAX_CHARS], list(dict.fromkeys(links)))


async def fetch(client: httpx.AsyncClient, url: str) -> Page:
    try:
        for _ in range(6):
            await _require_public(url)
            async with client.stream("GET", url, headers=HEADERS, timeout=20, follow_redirects=False) as r:
                if r.is_redirect:
                    url = urljoin(url, r.headers["location"])
                    continue
                if r.status_code >= 400:
                    raise FetchError(f"Site returned {r.status_code}")
                kind = r.headers.get("content-type", "text/html")
                if "html" not in kind and "text/" not in kind:
                    raise FetchError("Not a web page")
                body = bytearray()
                async for chunk in r.aiter_bytes():
                    body += chunk
                    if len(body) > MAX_BYTES:
                        break
                page = parse_html(url, bytes(body).decode(r.encoding or "utf-8", "replace"))
                if len(page.text) < MIN_CHARS:
                    raise FetchError("Page has almost no readable text")
                return page
        raise FetchError("Too many redirects")
    except (httpx.HTTPError, httpx.InvalidURL, ValueError, LookupError) as e:
        raise FetchError(str(e) or type(e).__name__)


def useful_links(page: Page, limit: int = 8) -> list[str]:
    """The same-site links most likely to carry commercial information, one per topic first."""
    here = [u for u in page.links if is_first_party(u, page.url) and source_key(u) != source_key(page.url)]
    picked = []
    for word in USEFUL_PATHS:
        matches = [u for u in here if word in urlsplit(u).path.lower() or domain(u).startswith(word)]
        if matches:
            best = min(matches, key=len)
            if best not in picked:
                picked.append(best)
    return picked[:limit]


_PUNCTUATION = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-", "\u00a0": " "})


def _squash(text: str) -> str:
    return re.sub(r"\s+", "", text.translate(_PUNCTUATION)).lower()


def quote_in_text(quote: str, text: str) -> bool:
    """True if the quote appears in the text, ignoring case, spacing and typographic punctuation.

    """
    parts = [p for p in (_squash(p) for p in re.split(r"\.\.\.|…", quote)) if p]
    if sum(map(len, parts)) < 12:
        return False
    haystack, position = _squash(text), 0
    for part in parts:
        found = haystack.find(part, position)
        if found < 0:
            return False
        position = found + len(part)
    return True
