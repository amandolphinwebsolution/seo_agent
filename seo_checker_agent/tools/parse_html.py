from __future__ import annotations

import re
from urllib.parse import urlparse

from bs4 import BeautifulSoup

from tools.models import ParseHTMLResult, ParsedSEOData
from tools.validators import validate_parse_result


def _absolute_url(href: str, base: str | None) -> str | None:
    if not href or href.startswith(("#", "javascript:", "mailto:", "tel:")):
        return None
    if href.startswith("http://") or href.startswith("https://"):
        return href
    if not base:
        return None
    from urllib.parse import urljoin

    return urljoin(base, href)


def parse_html(html: str, base_url: str | None = None) -> ParseHTMLResult:
    if not html or not html.strip():
        return ParseHTMLResult(success=False, error="empty_html")

    try:
        soup = BeautifulSoup(html, "lxml")
    except Exception as e:
        return ParseHTMLResult(success=False, error=f"parse_error:{e}")

    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else None

    meta_desc = None
    md = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
    if md and md.get("content"):
        meta_desc = md["content"].strip()

    headings: list[str] = []
    h1_count = 0
    for level in range(1, 7):
        for h in soup.find_all(f"h{level}"):
            t = h.get_text(" ", strip=True)
            if t:
                headings.append(f"H{level}: {t}")
            if level == 1:
                h1_count += 1

    images_missing_alt = 0
    large_images = 0
    unsized_images = 0
    for img in soup.find_all("img"):
        alt = img.get("alt")
        if alt is None or str(alt).strip() == "":
            images_missing_alt += 1
        w, h = img.get("width"), img.get("height")
        if not w or not h:
            unsized_images += 1
        src = (img.get("src") or "").lower()
        if any(x in src for x in (".png", ".jpg", ".jpeg", ".webp", ".gif")):
            large_images += 1

    canonical_url = None
    link = soup.find("link", attrs={"rel": lambda v: v and "canonical" in str(v).lower()})
    if link and link.get("href"):
        canonical_url = str(link["href"]).strip()

    internal = 0
    external = 0
    base = base_url
    if not base and canonical_url:
        base = canonical_url
    origin = urlparse(base).netloc if base else ""

    for a in soup.find_all("a", href=True):
        absu = _absolute_url(a["href"], base)
        if not absu:
            continue
        host = urlparse(absu).netloc
        if origin and host == origin:
            internal += 1
        elif not origin:
            if absu.startswith("http"):
                external += 1
        else:
            external += 1

    is_https = bool(base and base.startswith("https://"))
    has_viewport = bool(soup.find("meta", attrs={"name": re.compile("^viewport$", re.I)}))
    has_robots = bool(soup.find("meta", attrs={"name": re.compile("^robots$", re.I)}))
    has_charset = bool(soup.find("meta", attrs={"charset": True})) or bool(
        soup.find("meta", attrs={"http-equiv": re.compile("^content-type$", re.I)})
    )

    og = soup.find_all("meta", attrs={"property": re.compile("^og:", re.I)})
    open_graph_tags = len(og)

    text_len = len(soup.get_text(" ", strip=True))
    structured_content_score = min(100, max(0, int(text_len / 50)))

    aria_elements = len(soup.find_all(attrs={"aria-label": True})) + len(
        soup.find_all(attrs={"aria-labelledby": True})
    )
    interactive = len(soup.find_all(["button", "a", "input", "select", "textarea"]))

    forms_csrf = 0
    for form in soup.find_all("form"):
        tokens = form.find_all("input", attrs={"name": re.compile(r"(csrf|_token|authenticity)", re.I)})
        if not tokens:
            forms_csrf += 1

    inline_dw = 0
    for script in soup.find_all("script"):
        if script.string and "document.write" in script.string:
            inline_dw += 1

    mixed = 0
    if is_https:
        for tag in soup.find_all(["img", "script", "link", "iframe", "source", "video", "audio"]):
            u = tag.get("src") or tag.get("href")
            if isinstance(u, str) and u.startswith("http://"):
                mixed += 1

    sec_hint = {
        "forms_missing_csrf": forms_csrf,
        "inline_document_write": inline_dw,
        "mixed_http_assets": mixed,
    }

    data = ParsedSEOData(
        title=title,
        meta_description=meta_desc,
        headings=headings,
        images_missing_alt=images_missing_alt,
        internal_links=internal,
        external_links=external,
        canonical_url=canonical_url,
        base_url=base,
        is_https=is_https,
        has_viewport=has_viewport,
        has_robots_meta=has_robots,
        has_charset=has_charset,
        h1_count=h1_count,
        open_graph_tags=open_graph_tags,
        structured_content_score=structured_content_score,
        aria_elements=aria_elements,
        interactive_elements=interactive,
        forms_without_csrf_token=forms_csrf,
        inline_scripts_with_document_write=inline_dw,
        mixed_content_http_assets=mixed,
        security_headers_hint=sec_hint,
        image_count=len(soup.find_all("img")),
        script_count=len(soup.find_all("script")),
        unsized_images=unsized_images,
        large_image_hints=large_images,
    )

    result = ParseHTMLResult(success=True, data=data)
    try:
        validate_parse_result(result)
    except ValueError as e:
        return ParseHTMLResult(success=False, error=str(e))
    return result
