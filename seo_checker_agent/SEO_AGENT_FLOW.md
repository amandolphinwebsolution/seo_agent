# SEO Agent Complete Flow Documentation

## Overview
The SEO Agent is a multi-step pipeline that analyzes websites for SEO health using a **Planner-Executor** architecture with **RAG (Retrieval-Augmented Generation)**.

---

## 🔄 Architecture Overview

```
User Input → Planner → Executor → Tool Pipeline → Report
```

### Two Execution Modes:
1. **Full Pipeline** (`/audit`): Uses Planner + Executor
2. **ReAct Agent** (`/react`): Direct tool orchestration by Claude

---

## 📋 STEP-BY-STEP FLOW

### **PHASE 1: REQUEST HANDLING**

#### Entry Point Options:
```
Frontend UI ──┐
CLI Command  ├──→ run_agent.py ──→ Determines mode (audit vs react)
HTTP POST    ──┘
```

**Input Types:**
- Website URL: `https://example.com`
- GitHub Repo: `https://github.com/user/repo`
- Local File: `/path/to/index.html`

---

### **PHASE 2: PLANNING** (Full Pipeline Only)

```python
# File: planner/planner_agent.py
run_planner(user_request)
```

**What Happens:**
1. Claude creates a JSON task plan
2. Plan defines execution order and tool parameters
3. Saves to `planner/task_plan.csv`

**Default Plan (if Claude unavailable):**
```
Step | Action       | Tool           | Status
-----|--------------|----------------|--------
1    | Fetch source | fetch_source   | Pending
2    | Parse HTML   | parse_html     | Pending
3    | Analyze SEO  | analyze_seo    | Pending
4    | Write Report | report_writer  | Pending
```

---

### **PHASE 3: EXECUTION** 

#### **Tool 1️⃣: FETCH_SOURCE** 
**File:** `tools/fetch_source.py`

**Input:** URL, GitHub link, or local path

**Processing:**
```
┌─────────────────────────────────────┐
│ Is it a GitHub URL?                 │
├─────────────────────────────────────┤
│ YES → Try raw.githubusercontent.com │
│       - /main/index.html            │
│       - /master/index.html          │
│       - /main/README.md             │
│       - /master/README.md           │
├─────────────────────────────────────┤
│ NO → Is it HTTP/HTTPS URL?          │
│       YES → Fetch with httpx        │
│       Track: TTFB (Time To First    │
│               Byte) in milliseconds │
├─────────────────────────────────────┤
│ Otherwise → Read local file         │
└─────────────────────────────────────┘
```

**Output:**
```python
FetchSourceResult(
    success: bool,
    content: str,          # Raw HTML
    ttfb_ms: float | None, # Response time
    error: str | None
)
```

**Metrics Captured:**
- ✅ TTFB (Time To First Byte) - Performance metric
- ✅ HTTP Status
- ✅ Redirects followed

---

#### **Tool 2️⃣: PARSE_HTML**
**File:** `tools/parse_html.py`

**Input:** Raw HTML content + base_url

**Extracts:**
```python
ParsedSEOData(
    title: str,                      # <title> tag
    meta_description: str,           # <meta name="description">
    meta_keywords: str,              # <meta name="keywords">
    headings: list[str],             # H1-H6 tags
    links: list[str],                # Internal & external links
    images: list[dict],              # IMG tags + alt text
    structured_data: dict,           # JSON-LD, microdata
    base_url: str,                   # URL for resolving relative links
    word_count: int,                 # Total words
    canonical_url: str | None        # <link rel="canonical">
)
```

**Key Validations:**
- ✅ Proper HTML structure
- ✅ Link resolution (relative → absolute)
- ✅ Meta tag extraction
- ✅ Schema.org detection

---

#### **Tool 3️⃣: ANALYZE_SEO**
**File:** `tools/analyze_seo.py`

**Input:** Parsed HTML data + raw HTML + TTFB

**Runs 4 Audit Modules:**

##### **Module A: Technical SEO**
```
Checks:
├─ Heading Hierarchy (H1 → H2 → H3 order)
├─ Keyword Density (words ÷ total words ratio)
├─ Performance (TTFB < 1000ms = good)
├─ Internal Links (valid and crawlable)
├─ URL Structure (friendly URLs)
└─ Sitemap/Robots.txt
```

##### **Module B: On-Page SEO**
```
Checks:
├─ Title Tag (50-60 characters)
├─ Meta Description (150-160 characters)
├─ H1 Tag (unique per page)
├─ Content Structure (balanced use of headings)
├─ Image Alt Text (all images have alt)
├─ Mobile Responsiveness hints
└─ Internal Link Strategy
```

##### **Module C: Accessibility (WCAG 2.1)**
```
Checks:
├─ Semantic HTML (proper use of <main>, <nav>, etc.)
├─ ARIA Labels (for interactive elements)
├─ Color Contrast (meets WCAG standards)
├─ Form Labels (associated with inputs)
├─ Keyboard Navigation support
└─ Screen reader compatibility
```

##### **Module D: Security**
```
Checks:
├─ HTTPS/SSL (for URLs)
├─ Security Headers (X-Frame-Options, etc.)
├─ Structured Data (JSON-LD validation)
├─ XSS Prevention (no inline scripts)
└─ CSP Headers
```

**Output:**
```python
SEOAnalysisResult(
    success: bool,
    technical_score: int,      # 0-100
    onpage_score: int,         # 0-100
    accessibility_score: int,  # 0-100
    security_score: int,       # 0-100
    overall_score: int,        # Average of above
    issues: list[SEOIssue],
    recommendations: list[str],
    error: str | None
)
```

**Issue Structure:**
```python
SEOIssue(
    category: str,             # "Technical", "On-Page", etc.
    issue: str,                # Description
    severity: str,             # "Critical", "Warning", "Info"
    suggestion: str            # How to fix
)
```

---

#### **Tool 4️⃣: REPORT_WRITER**
**File:** `tools/report_writer.py`

**Input:** Analysis results

**Generates:**
```
reports/seo_report.pdf
├─ Executive Summary
├─ Score Breakdown (chart)
├─ Issues by Category
├─ Detailed Recommendations
├─ Audit Timestamp
└─ Next Steps
```

**Export Formats:**
- 📄 PDF (default)
- 📊 JSON (for API consumption)
- 📋 CSV (for spreadsheets)

---

### **PHASE 4: STATE MANAGEMENT**

**Execution State (passed between tools):**
```python
state = {
    "html": "...",              # Raw HTML from fetch_source
    "parsed": ParsedSEOData,    # Output from parse_html
    "analysis": SEOAnalysisResult, # Output from analyze_seo
    "ttfb_ms": 234.5,           # Performance metric
    "user_source": "https://..."
}
```

Each tool takes state, processes it, adds output back to state.

---

### **PHASE 5: TRACKING & DEBUGGING**

**CSV File:** `planner/task_plan.csv`
```
step | action         | tool           | status
-----|----------------|----------------|--------------------
1    | Fetch source   | fetch_source   | Done
2    | Parse HTML     | parse_html     | Done
3    | Analyze SEO    | analyze_seo    | Done
4    | Write Report   | report_writer  | Done
```

**Status Values:**
- `Pending` - Not started
- `Done` - Completed successfully
- `Failed:<error>` - Failed with error message

---

## 🚀 EXECUTION MODES

### **Mode 1: Full Pipeline** (`audit`)
```
User Input
    ↓
Planner (creates task CSV)
    ↓
Executor (runs step-by-step from CSV)
    ↓
Sequential Tool Execution
    ↓
Report
```

**Advantages:**
- ✅ Predictable order
- ✅ Error recovery per step
- ✅ Progress tracking
- ✅ Fallback plan if Claude unavailable

---

### **Mode 2: ReAct Agent** (`react`)
```
User Input
    ↓
Claude (with tools available)
    ↓
Claude Decides:
  - Which tool to call next
  - What params to use
  - When to stop
    ↓
Tool Results → Observation → Think → Act Loop
    ↓
Claude Stops with "end_turn"
    ↓
Report
```

**Advantages:**
- ✅ Flexible decision making
- ✅ Can skip unnecessary steps
- ✅ Handles edge cases better

---

## 📊 Data Flow Diagram

```
┌─────────────────┐
│  User Source    │
│ (URL/Repo/Path) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ fetch_source()  │  HTTP request / File read
│                 │  Returns: HTML + TTFB
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ parse_html()    │  Extract structure
│                 │  Returns: ParsedSEOData
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ analyze_seo()   │  4-module audit
│                 │  Returns: Analysis results
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ report_writer() │  Generate PDF
│                 │  Returns: seo_report.pdf
└────────┬────────┘
         │
         ▼
    ✅ Complete
```

---

## 🧠 RAG Integration (Memory System)

**Purpose:** Provide SEO context to Claude

**Files:** `memory/seo_docs/`
```
├─ core_web_vitals.txt    (Google metrics)
├─ google_lighthouse.txt   (Performance scoring)
├─ seo_best_practices.txt  (Industry standards)
└─ wcag_2_1.txt           (Accessibility guidelines)
```

**Workflow:**
1. `ensure_collection_ingested()` - Loads docs into ChromaDB
2. Planner/Agent queries: "What's the best practice for title tags?"
3. ChromaDB returns relevant SEO docs
4. Claude uses context for better planning

---

## ⚡ Performance Metrics

| Component | Typical Time |
|-----------|-------------|
| Fetch source | 0.5-5s (depends on URL) |
| Parse HTML | 50-200ms |
| Analyze SEO | 100-300ms |
| Report writing | 500ms-2s |
| **Total** | **1-8 seconds** |

---

## 🔍 Example: Full Execution Flow

### **Command:**
```bash
python run_agent.py audit --source https://example.com
```

### **What Happens:**

**Step 1: Planner**
```
Input: "Create an SEO audit plan for https://example.com"
Output: [
  {"step": 1, "tool": "fetch_source", "params": {"source": "https://example.com"}},
  {"step": 2, "tool": "parse_html", "params": {"html": "__FROM_STATE__"}},
  {"step": 3, "tool": "analyze_seo", "params": {"parsed_data": "__FROM_STATE__"}},
  {"step": 4, "tool": "report_writer", "params": {"analysis_result": "__FROM_STATE__"}}
]
```

**Step 2: Executor - fetch_source**
```
HTTP GET https://example.com
TTFB: 234ms
Content: <!DOCTYPE html><html>...</html>
State: {html: "<!DOCTYPE...", ttfb_ms: 234}
```

**Step 3: Executor - parse_html**
```
Input: state["html"]
Parse: Extract title, meta, headings, links, images
State: {html: "...", parsed: ParsedSEOData(...)}
```

**Step 4: Executor - analyze_seo**
```
Input: state["parsed"], state["html"], state["ttfb_ms"]
Module 1: Technical = 78/100 (good TTFB, some link issues)
Module 2: On-Page = 85/100 (good meta tags, missing H1)
Module 3: Accessibility = 72/100 (WCAG issues)
Module 4: Security = 90/100 (HTTPS good, headers ok)
Overall: 81/100
State: {analysis: SEOAnalysisResult(...)}
```

**Step 5: Executor - report_writer**
```
Input: state["analysis"]
Output: reports/seo_report.pdf
Contains: Scores, issues, recommendations
```

---

## 🛠️ Tool Registry

**Location:** `tools/registry.py`

```python
TOOL_REGISTRY = {
    "fetch_source": fetch_source,      # Get HTML content
    "parse_html": parse_html,          # Extract structure
    "analyze_seo": analyze_seo,        # Run audit
    "report_writer": report_writer,    # Generate PDF
}
```

Each tool must return a Pydantic model with:
- `success: bool` - Did it work?
- `data: dict | None` - Results
- `error: str | None` - Error message

---

## 📝 Key Files Reference

| File | Purpose |
|------|---------|
| `run_agent.py` | Entry point (CLI + HTTP server) |
| `agent.py` | ReAct loop implementation |
| `planner/planner_agent.py` | Creates task plan |
| `planner/executor_agent.py` | Executes tasks sequentially |
| `tools/fetch_source.py` | Downloads/reads HTML |
| `tools/parse_html.py` | Extracts SEO elements |
| `tools/analyze_seo.py` | Runs audit modules |
| `tools/report_writer.py` | Generates PDF |
| `memory/ingest.py` | Loads SEO docs to ChromaDB |
| `planner/task_plan.csv` | Tracks execution progress |

---

## 🎯 Next Steps

1. **Run full pipeline:** `python run_agent.py audit --source https://example.com`
2. **Check report:** Open `reports/seo_report.pdf`
3. **View execution log:** Check `planner/task_plan.csv`
4. **Test locally:** Use `sample_data/sample.html`
5. **Customize:** Modify audit rules in `tools/analyze_seo.py`

