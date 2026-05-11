"""
Heuristic / placeholder Core Web Vitals when Lighthouse is not integrated.
Documented proxies: TTFB may be measured from HTTP; LCP/CLS are estimated from HTML structure.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CoreWebVitalsEstimate:
    lcp_seconds: float
    cls_score: float
    ttfb_ms: float
    page_speed_score: int


def estimate_from_html_signals(
    *,
    ttfb_ms: float | None,
    image_count: int,
    script_count: int,
    large_images: int,
    unsized_images: int,
) -> CoreWebVitalsEstimate:
    """Rough estimates for demo-grade audits (not a substitute for field data)."""
    base_lcp = 2.0 + min(image_count, 20) * 0.08 + min(script_count, 30) * 0.04
    lcp = min(8.0, base_lcp + large_images * 0.15)

    cls = min(1.0, unsized_images * 0.05 + max(0, script_count - 10) * 0.002)

    ttfb = float(ttfb_ms) if ttfb_ms is not None else 400.0

    # Simple page speed score from proxies
    speed = 100
    if ttfb > 800:
        speed -= 25
    elif ttfb > 400:
        speed -= 12
    if lcp > 4:
        speed -= 30
    elif lcp > 2.5:
        speed -= 15
    if cls > 0.25:
        speed -= 20
    elif cls > 0.1:
        speed -= 10
    speed = max(0, min(100, speed))

    return CoreWebVitalsEstimate(
        lcp_seconds=round(lcp, 2),
        cls_score=round(cls, 3),
        ttfb_ms=round(ttfb, 1),
        page_speed_score=int(speed),
    )
