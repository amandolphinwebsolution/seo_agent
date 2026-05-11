from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ToolResult(BaseModel):
    success: bool
    error: Optional[str] = None


class FetchSourceInput(BaseModel):
    source: str


class FetchSourceResult(ToolResult):
    source_type: Optional[str] = None
    content: Optional[str] = None
    ttfb_ms: Optional[float] = None


class ParsedSEOData(BaseModel):
    title: Optional[str] = None
    meta_description: Optional[str] = None
    headings: List[str] = Field(default_factory=list)
    images_missing_alt: int = 0
    internal_links: int = 0
    external_links: int = 0
    canonical_url: Optional[str] = None
    # Extended signals for analyzers (still one structured model)
    base_url: Optional[str] = None
    is_https: bool = False
    has_viewport: bool = False
    has_robots_meta: bool = False
    has_charset: bool = False
    h1_count: int = 0
    open_graph_tags: int = 0
    structured_content_score: int = 0
    aria_elements: int = 0
    interactive_elements: int = 0
    forms_without_csrf_token: int = 0
    inline_scripts_with_document_write: int = 0
    mixed_content_http_assets: int = 0
    security_headers_hint: dict = Field(default_factory=dict)
    image_count: int = 0
    script_count: int = 0
    unsized_images: int = 0
    large_image_hints: int = 0


class ParseHTMLResult(ToolResult):
    data: Optional[ParsedSEOData] = None


class SEOIssue(BaseModel):
    category: str
    issue: str
    severity: str
    suggestion: str


class SEOAnalysisResult(ToolResult):
    overall_score: int = 0
    technical_score: int = 0
    onpage_score: int = 0
    accessibility_score: int = 0
    security_score: int = 0
    issues: List[SEOIssue] = Field(default_factory=list)


class ReportResult(ToolResult):
    report_path: Optional[str] = None
