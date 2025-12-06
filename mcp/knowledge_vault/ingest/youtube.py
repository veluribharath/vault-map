from __future__ import annotations

from typing import Optional
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi


def _extract_video_id(url_or_id: str) -> str:
    # If already looks like an ID
    if len(url_or_id) == 11 and "http" not in url_or_id:
        return url_or_id
    parsed = urlparse(url_or_id)
    if parsed.hostname and "youtu" in parsed.hostname:
        if parsed.path.startswith("/watch"):
            query = parse_qs(parsed.query)
            return query.get("v", [""])[0]
        if parsed.path.startswith(("/embed/", "/v/")):
            return parsed.path.split("/")[2]
        if parsed.hostname == "youtu.be":
            return parsed.path.lstrip("/")
    return url_or_id


def load_youtube_transcript(url_or_id: str) -> tuple[str, Optional[str]]:
    video_id = _extract_video_id(url_or_id)
    transcript = YouTubeTranscriptApi.get_transcript(video_id)
    text = "\n".join([item["text"] for item in transcript if item.get("text")])
    return text, f"https://www.youtube.com/watch?v={video_id}"

