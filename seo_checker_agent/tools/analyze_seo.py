from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

import httpx

from tools.mock_data import estimate_from_html_signals
from tools.models import SEOAnalysisResult, SEOIssue, ParsedSEOData
from tools.validators import validate_analysis_scores, validate_parsed_data, validate_priority_severity


def _issue(category: str, issue: str, severity: str, suggestion: str) -> SEOIssue:
    return SEOIssue(category=category, issue=issue, severity=severity, suggestion=suggestion)


def _heading_levels(headings: list[str]) -> list[int]:
    levels: list[int] = []
    for h in headings:
        m = re.match(r"^H(\d):", h, re.I)
        if m:
            levels.append(int(m.group(1)))
    return levels


def _hierarchy_ok(levels: list[int]) -> bool:
    if not levels:
        return True
    prev = levels[0]
    for lv in levels[1:]:
        if lv > prev + 1:
            return False
        prev = lv
    return True


def _keyword_density_score(text: str, keyword: str | None = None) -> tuple[int, str | None]:
    words = re.findall(r"[a-zA-Z]{3,}", text.lower())
    if not words:
        return 50, None
    if not keyword:
        keyword = words[0] if words else "content"
    c = words.count(keyword.lower())
    ratio = c / max(1, len(words))
    if ratio < 0.005:
        return 40, "low"
    if ratio > 0.05:
        return 45, "high"
    return 85, None


def _check_sitemap_robots(base: str | None) -> tuple[bool, bool]:
    if not base or not (base.startswith("http://") or base.startswith("https://")):
        return False, False
    root = f"{urlparse(base).scheme}://{urlparse(base).netloc}"
    sm = False
    rb = False
    try:
        with httpx.Client(follow_redirects=True, timeout=8.0) as client:
            r = client.get(root.rstrip("/") + "/sitemap.xml")
            sm = r.status_code == 200 and ("<urlset" in r.text or "<sitemapindex" in r.text)
    except Exception:
        pass
    try:
        with httpx.Client(follow_redirects=True, timeout=8.0) as client:
            r = client.get(root.rstrip("/") + "/robots.txt")
            rb = r.status_code == 200 and "user-agent" in r.text.lower()
    except Exception:
        pass
    return sm, rb


def _broken_internal_links(html: str, base: str | None) -> int:
    if not base or not (base.startswith("http://") or base.startswith("https://")):
        return 0
    from bs4 import BeautifulSoup
    from urllib.parse import urljoin

    soup = BeautifulSoup(html, "lxml")
    origin = urlparse(base).netloc
    broken = 0
    checked = 0
    with httpx.Client(follow_redirects=True, timeout=6.0) as client:
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith(("#", "javascript:", "mailto:", "tel:")):
                continue
            absu = urljoin(base, href)
            if urlparse(absu).netloc != origin:
                continue
            if checked >= 15:
                break
            checked += 1
            try:
                head = client.head(absu)
                if head.status_code >= 400:
                    r = client.get(absu)
                    if r.status_code >= 400:
                        broken += 1
            except Exception:
                broken += 1
    return broken


def analyze_seo(
    parsed_data: ParsedSEOData | dict[str, Any],
    raw_html: str | None = None,
    ttfb_ms: float | None = None,
) -> SEOAnalysisResult:
    """
    Analyze Technical, On-page, Accessibility, and Security SEO.
    Executor may pass raw_html / ttfb_ms for deeper checks (not required for schema-only calls).
    """
    rh = raw_html
    ttfb_val = ttfb_ms
    if isinstance(parsed_data, dict):
        raw_dict = dict(parsed_data)
        rh = rh or raw_dict.pop("__raw_html__", None)
        if ttfb_val is None:
            ttfb_val = raw_dict.pop("__ttfb_ms__", None)
        try:
            d = ParsedSEOData.model_validate(raw_dict)
        except Exception as e:
            return SEOAnalysisResult(success=False, error=f"invalid_parsed_data:{e}")
    else:
        d = validate_parsed_data(parsed_data)

    issues: list[SEOIssue] = []

    def add_issue(category: str, issue: str, severity: str, suggestion: str) -> None:
        issues.append(_issue(category, issue, severity, suggestion))

    tech_points: list[float] = []
    onpage_points: list[float] = []
    a11y_points: list[float] = []
    sec_points: list[float] = []

    cwv = estimate_from_html_signals(
        ttfb_ms=ttfb_val,
        image_count=d.image_count,
        script_count=d.script_count,
        large_images=d.large_image_hints,
        unsized_images=d.unsized_images,
    )

    # Technical: LCP, CLS, TTFB, mobile, HTTPS, canonical, sitemap, robots, broken links, page speed
    lcp_ok = cwv.lcp_seconds <= 2.5
    cls_ok = cwv.cls_score <= 0.1
    ttfb_ok = cwv.ttfb_ms <= 800
    tech_points.append(100 if lcp_ok else 55)
    tech_points.append(100 if cls_ok else 55)
    tech_points.append(100 if ttfb_ok else 60)
    if not lcp_ok:
        add_issue("technical", "LCP proxy above good threshold", "medium", "Optimize images, reduce render-blocking JS, improve server response.")
    if not cls_ok:
        add_issue("technical", "CLS proxy suggests layout shift risk", "medium", "Set explicit dimensions on media and reserve space for dynamic content.")
    if not ttfb_ok:
        add_issue("technical", "TTFB appears slow", "medium", "Improve caching, CDN, and origin response time.")

    mobile_ok = d.has_viewport
    tech_points.append(100 if mobile_ok else 40)
    if not mobile_ok:
        add_issue("technical", "Missing viewport meta (mobile)", "high", "Add a responsive viewport meta tag.")

    base = d.base_url or d.canonical_url
    https_ok = bool(base and base.startswith("https://")) or d.is_https
    tech_points.append(100 if https_ok else 30)
    if not https_ok:
        add_issue("technical", "HTTPS not indicated for this page", "high", "Serve the site over HTTPS and update canonical URLs.")

    canon_ok = bool(d.canonical_url)
    tech_points.append(100 if canon_ok else 65)
    if not canon_ok:
        add_issue("technical", "Missing canonical tag", "medium", "Add a link rel=canonical pointing to the preferred URL.")

    sm, rb = _check_sitemap_robots(base)
    tech_points.append(100 if sm else 50)
    tech_points.append(100 if rb else 50)
    if not sm:
        add_issue("technical", "sitemap.xml not detected at origin", "low", "Publish an XML sitemap and reference it in robots.txt.")
    if not rb:
        add_issue("technical", "robots.txt not detected or weak", "low", "Add robots.txt with crawl directives.")

    broken = _broken_internal_links(rh or "", base) if rh else 0
    tech_points.append(100 if broken == 0 else max(40, 100 - broken * 10))
    if broken:
        add_issue("technical", f"Internal links likely broken ({broken} sample failures)", "high", "Fix or redirect broken internal URLs.")

    tech_points.append(cwv.page_speed_score)
    if cwv.page_speed_score < 70:
        add_issue("technical", "Page speed proxy score is low", "medium", "Compress assets, defer non-critical JS, and optimize images.")

    technical_score = int(sum(tech_points) / max(1, len(tech_points)))

    # On-page
    title_ok = bool(d.title and 10 <= len(d.title) <= 70)
    onpage_points.append(100 if title_ok else 50)
    if not d.title:
        add_issue("onpage", "Missing title tag", "high", "Add a unique title between ~10 and 70 characters.")
    elif len(d.title) > 70 or len(d.title) < 10:
        add_issue("onpage", "Title length outside common optimal range", "low", "Tune title length for SERP display and clarity.")

    desc = d.meta_description or ""
    desc_ok = bool(desc) and len(desc) <= 160
    onpage_points.append(100 if desc_ok else 55)
    if not desc:
        add_issue("onpage", "Missing meta description", "medium", "Add a compelling meta description under 160 characters.")
    elif len(desc) > 160:
        add_issue("onpage", "Meta description over 160 characters", "low", "Shorten to reduce truncation in snippets.")

    h1_ok = d.h1_count == 1
    onpage_points.append(100 if h1_ok else 45)
    if d.h1_count == 0:
        add_issue("onpage", "No H1 found", "high", "Use exactly one H1 describing the main topic.")
    elif d.h1_count > 1:
        add_issue("onpage", "Multiple H1 elements", "medium", "Consolidate to a single H1 per page.")

    levels = _heading_levels(d.headings)
    hier_ok = _hierarchy_ok(levels)
    onpage_points.append(100 if hier_ok else 60)
    if not hier_ok:
        add_issue("onpage", "Heading hierarchy may skip levels", "medium", "Follow H1 → H2 → H3 without large jumps.")

    body = " ".join(h.replace("H", "") for h in d.headings)
    kd_score, kd_flag = _keyword_density_score(body + " " + (d.title or ""))
    onpage_points.append(kd_score)
    if kd_flag == "low":
        add_issue("onpage", "Keyword usage appears sparse", "low", "Use clear topical language aligned with target queries.")
    if kd_flag == "high":
        add_issue("onpage", "Keyword density may be high", "low", "Avoid stuffing; keep language natural.")

    onpage_points.append(100 if d.internal_links > 0 else 55)
    if d.internal_links == 0:
        add_issue("onpage", "No internal links detected", "medium", "Add internal links to related pages.")

    onpage_points.append(100 if d.external_links > 0 else 70)
    if d.external_links == 0:
        add_issue("onpage", "No external links detected", "info", "Consider citing authoritative external sources where appropriate.")

    alt_ok = d.images_missing_alt == 0
    onpage_points.append(100 if alt_ok else max(40, 100 - d.images_missing_alt * 15))
    if not alt_ok:
        add_issue("onpage", f"Images missing alt text ({d.images_missing_alt})", "high", "Add descriptive alt attributes to images.")

    onpage_points.append(min(100, d.structured_content_score))
    if d.structured_content_score < 30:
        add_issue("onpage", "Thin main content", "medium", "Expand useful, readable body content.")

    og_ok = d.open_graph_tags >= 2
    onpage_points.append(100 if og_ok else 55)
    if not og_ok:
        add_issue("onpage", "Open Graph tags incomplete or missing", "low", "Add og:title, og:description, og:type.")

    onpage_score = int(sum(onpage_points) / max(1, len(onpage_points)))

    # Accessibility
    a11y_points.append(100 if alt_ok else max(35, 100 - d.images_missing_alt * 20))
    a11y_points.append(100 if d.aria_elements > 0 or d.interactive_elements == 0 else 70)
    if d.interactive_elements and d.aria_elements == 0:
        add_issue("accessibility", "Limited ARIA labeling on interactive controls", "medium", "Ensure buttons/inputs have accessible names.")

    # Color contrast cannot be measured from HTML alone — neutral score
    a11y_points.append(80)

    sem_ok = d.has_charset and bool(levels)
    a11y_points.append(100 if sem_ok else 65)
    if not d.has_charset:
        add_issue("accessibility", "Charset not clearly declared", "low", "Declare UTF-8 with meta charset.")

    a11y_points.append(85 if d.interactive_elements < 200 else 75)

    accessibility_score = int(sum(a11y_points) / max(1, len(a11y_points)))

    # Security
    sec_points.append(100 if https_ok else 25)
    sec_points.append(100 if d.forms_without_csrf_token == 0 else max(40, 100 - d.forms_without_csrf_token * 20))
    if d.forms_without_csrf_token:
        add_issue("security", "Forms may lack CSRF tokens", "high", "Add anti-CSRF tokens to state-changing forms.")

    xss_risk = d.inline_scripts_with_document_write > 0
    sec_points.append(55 if xss_risk else 90)
    if xss_risk:
        add_issue("security", "document.write detected in inline script", "medium", "Avoid document.write; refactor dynamic content safely.")

    sec_points.append(70 if not https_ok else (100 if d.mixed_content_http_assets == 0 else 45))
    if https_ok and d.mixed_content_http_assets:
        add_issue("security", "Mixed content (HTTP assets on HTTPS)", "high", "Upgrade asset URLs to HTTPS.")

    sec_points.append(65)
    if not https_ok:
        add_issue("security", "HTTPS not enforced", "high", "Enforce TLS sitewide.")

    security_score = int(sum(sec_points) / max(1, len(sec_points)))

    overall = int(
        (technical_score * 35 + onpage_score * 35 + accessibility_score * 15 + security_score * 15) / 100
    )

    result = SEOAnalysisResult(
        success=True,
        overall_score=overall,
        technical_score=technical_score,
        onpage_score=onpage_score,
        accessibility_score=accessibility_score,
        security_score=security_score,
        issues=issues,
    )
    try:
        validate_analysis_scores(result)
        validate_priority_severity(result.issues)
    except Exception as e:
        return SEOAnalysisResult(success=False, error=f"validation_failed:{e}")

    return result
