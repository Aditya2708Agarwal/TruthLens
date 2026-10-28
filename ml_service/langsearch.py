"""Small, replaceable LangSearch adapter. Only server-side code sees the API key."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


API_URL = "https://api.langsearch.com/v1/web-search"
ACADEMIC_DOMAINS = [
    "arxiv.org", "aclanthology.org", "pubmed.ncbi.nlm.nih.gov",
    "nature.com", "science.org", "ieeexplore.ieee.org",
]


@dataclass(frozen=True)
class WebPage:
    title: str
    url: str
    text: str
    source_type: str


class SearchError(Exception):
    """A search failed; local verification can still complete."""


def _source_type(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    if host in {"arxiv.org", "aclanthology.org", "pubmed.ncbi.nlm.nih.gov"}:
        return "research-paper"
    if host.endswith(".gov") or host.endswith(".gov.in") or host.endswith(".edu"):
        return "official-documentation"
    return "web-page"


class LangSearchClient:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key if api_key is not None else os.getenv("LANGSEARCH_API_KEY", "")

    @property
    def configured(self) -> bool:
        return bool(self.api_key.strip())

    def search(self, claim: str, *, question: str | None = None, academic: bool = False) -> list[WebPage]:
        if not self.configured:
            return []
        query = f"{claim} {question}" if question and len(claim) < 90 else claim
        payload: dict = {
            "query": query[:1000],
            "count": 5,
            "contents": {"text": {"max_characters": 3000}},
        }
        if academic:
            payload["includeDomains"] = ACADEMIC_DOMAINS
        request = Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=12) as response:
                result = json.load(response)
        except (HTTPError, URLError, TimeoutError, ValueError) as error:
            raise SearchError("LangSearch request failed") from error
        if not isinstance(result, dict) or str(result.get("code")) != "200":
            raise SearchError("LangSearch returned an unsuccessful response")
        data = result.get("data")
        web_pages = data.get("webPages") if isinstance(data, dict) else None
        pages = web_pages.get("value", []) if isinstance(web_pages, dict) else None
        if not isinstance(pages, list):
            raise SearchError("LangSearch returned an invalid result list")
        found: list[WebPage] = []
        seen: set[str] = set()
        for page in pages:
            if not isinstance(page, dict):
                continue
            url = page.get("url")
            title = page.get("name")
            page_text = page.get("text")
            if not all(isinstance(value, str) for value in (url, title, page_text)):
                continue
            parsed = urlparse(url)
            if parsed.scheme not in {"http", "https"} or not parsed.hostname or url in seen:
                continue
            if academic and not any(parsed.hostname == domain or parsed.hostname.endswith(f".{domain}") for domain in ACADEMIC_DOMAINS):
                continue
            cleaned = " ".join(page_text.split())
            if len(cleaned) < 80:
                continue
            seen.add(url)
            found.append(WebPage(title=title.strip()[:250], url=url, text=cleaned,
                                 source_type=_source_type(url)))
        return found


def passages(page: WebPage, max_chars: int = 850) -> list[dict]:
    """Chunk page text before embedding and NLI, retaining its original URL."""
    words = page.text.split()
    chunks: list[dict] = []
    current: list[str] = []
    size = 0
    for word in words:
        if current and size + len(word) + 1 > max_chars:
            chunks.append({"id": f"web:{page.url}:{len(chunks)}", "title": page.title,
                           "passage": " ".join(current), "sourceType": page.source_type,
                           "url": page.url, "origin": "langsearch"})
            current, size = [], 0
        current.append(word)
        size += len(word) + 1
    if current:
        chunks.append({"id": f"web:{page.url}:{len(chunks)}", "title": page.title,
                       "passage": " ".join(current), "sourceType": page.source_type,
                       "url": page.url, "origin": "langsearch"})
    return chunks
