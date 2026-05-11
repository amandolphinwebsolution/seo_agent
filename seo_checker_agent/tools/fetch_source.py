from __future__ import annotations

import re
import time
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import httpx

from tools.models import FetchSourceResult


def _is_github_url(source: str) -> bool:
    u = urlparse(source.strip())
    return u.netloc in {"github.com", "www.github.com"}


def _github_raw_candidates(repo_url: str) -> list[str]:
    """Try common raw URLs for a GitHub repo (no git clone)."""
    m = re.match(
        r"^https?://(?:www\.)?github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$",
        repo_url.strip().rstrip("/"),
    )
    if not m:
        return []
    owner, repo = m.group(1), m.group(2)
    bases = [
        f"https://raw.githubusercontent.com/{owner}/{repo}/main/index.html",
        f"https://raw.githubusercontent.com/{owner}/{repo}/master/index.html",
        f"https://raw.githubusercontent.com/{owner}/{repo}/main/README.md",
        f"https://raw.githubusercontent.com/{owner}/{repo}/master/README.md",
    ]
    return bases


def _fetch_url(url: str, track_ttfb: bool = False) -> tuple[Optional[str], Optional[float]]:
    ttfb_ms: Optional[float] = None
    try:
        with httpx.Client(follow_redirects=True, timeout=30.0) as client:
            if track_ttfb:
                t0 = time.perf_counter()
                with client.stream("GET", url) as resp:
                    first = False
                    buf: list[bytes] = []
                    for chunk in resp.iter_bytes():
                        if not first:
                            ttfb_ms = (time.perf_counter() - t0) * 1000.0
                            first = True
                        buf.append(chunk)
                    text = b"".join(buf).decode(resp.encoding or "utf-8", errors="replace")
                    return text, ttfb_ms
            resp = client.get(url)
            resp.raise_for_status()
            return resp.text, None
    except Exception:
        return None, ttfb_ms


def _read_local_folder(folder: str) -> tuple[Optional[str], str]:
    root = Path(folder).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        return None, "local_path_not_found"
    candidates = sorted(root.rglob("*.html")) + sorted(root.rglob("*.htm"))
    if not candidates:
        return None, "no_html_in_folder"
    # Prefer index.html
    preferred = [p for p in candidates if p.name.lower() in {"index.html", "index.htm"}]
    pick = preferred[0] if preferred else candidates[0]
    try:
        return pick.read_text(encoding="utf-8", errors="replace"), "local_folder"
    except OSError:
        return None, "read_error"


def fetch_source(source: str) -> FetchSourceResult:
    """Fetch HTML from a website URL, GitHub repo URL, or local folder path."""
    s = source.strip()
    if not s:
        return FetchSourceResult(success=False, error="empty_source")

    if s.startswith("http://") or s.startswith("https://"):
        if _is_github_url(s):
            last_err = None
            for raw in _github_raw_candidates(s):
                html, _ = _fetch_url(raw)
                if html:
                    return FetchSourceResult(
                        success=True,
                        source_type="github",
                        content=html,
                    )
                last_err = "github_fetch_failed"
            return FetchSourceResult(success=False, error=last_err or "github_fetch_failed")

        html, ttfb = _fetch_url(s, track_ttfb=True)
        if html is None:
            return FetchSourceResult(success=False, error="http_fetch_failed")
        return FetchSourceResult(
            success=True,
            source_type="website",
            content=html,
            ttfb_ms=ttfb,
        )

    # Local file or folder
    p = Path(s).expanduser()
    if p.is_file() and p.suffix.lower() in {".html", ".htm"}:
        try:
            return FetchSourceResult(
                success=True,
                source_type="local_file",
                content=p.read_text(encoding="utf-8", errors="replace"),
            )
        except OSError as e:
            return FetchSourceResult(success=False, error=str(e))

    html, err = _read_local_folder(s)
    if html:
        return FetchSourceResult(success=True, source_type="local_folder", content=html)
    return FetchSourceResult(success=False, error=err)
