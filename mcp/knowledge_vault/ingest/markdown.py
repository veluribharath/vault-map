from __future__ import annotations

from typing import Tuple

import frontmatter
from bs4 import BeautifulSoup
import markdown as md


def load_markdown_text(path: str) -> Tuple[str, dict]:
    """
    Loads markdown, returning (text, frontmatter_metadata).
    """
    post = frontmatter.load(path)
    html = md.markdown(post.content)
    text = BeautifulSoup(html, "html.parser").get_text(separator="\n")
    meta = post.metadata or {}
    return text, meta

