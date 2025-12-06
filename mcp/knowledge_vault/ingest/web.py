from __future__ import annotations

from typing import Optional

import httpx
from bs4 import BeautifulSoup


async def load_web_page(url: str, timeout: float = 10.0) -> tuple[str, Optional[str]]:
    """
    Fetches a web page and returns cleaned text plus title.
    """
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.get(url)
        resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.extract()
    text = soup.get_text(separator="\n")
    title = soup.title.string.strip() if soup.title and soup.title.string else None
    cleaned = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    return cleaned, title

