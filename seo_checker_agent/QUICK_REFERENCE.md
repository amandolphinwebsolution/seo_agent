# SEO Agent - Quick Reference Card

## 🎯 What It Does

```
Input (URL/Repo/File) 
       ↓
Fetch HTML Content
       ↓
Parse & Extract Elements
       ↓
Run 4 SEO Audit Modules
       ↓
Generate Scored Report (0-100)
       ↓
Output: PDF + JSON
```

---

## 🚀 Quick Start

### **1. Setup** (One time)
```bash
cd seo_checker_agent
pip install -r requirements.txt
echo "GROQ_API_KEY=gsk_..." > .env
```

### **2. Run Audit**
```bash
# Option A: Website
python run_agent.py audit --source https://example.com

# Option B: GitHub Repo
python run_agent.py audit --source https://github.com/user/repo

# Option C: Local File
python run_agent.py audit --source sample_data/sample.html

# Option D: Web UI
python run_agent.py --serve --port 8765
# Then open: http://127.0.0.1:8765
```

### **3. Get Report**
```bash
# Report saved to: reports/seo_report.pdf
open reports/seo_report.pdf
```

---

## 📊 Pipeline Overview

```
USER INPUT
    ↓
┌───────────────────────┐
│   PLANNER AGENT       │  Creates task sequence
│ (Claude decides flow) │
└─────────┬─────────────┘
          ↓
┌───────────────────────────────────────────┐
│         EXECUTOR AGENT (Sequential)       │
├───────────────────────────────────────────┤
│ ┌─────────────────────────────────────┐  │
│ │ 1️⃣  FETCH_SOURCE                   │  │
│ │    Downloads HTML / reads file     │  │
│ └─────────────┬───────────────────────┘  │
│               ↓                           │
│ ┌─────────────────────────────────────┐  │
│ │ 2️⃣  PARSE_HTML                     │  │
│ │    Extracts structure/metadata     │  │
│ └─────────────┬───────────────────────┘  │
│               ↓                           │
│ ┌─────────────────────────────────────┐  │
│ │ 3️⃣  ANALYZE_SEO                    │  │
│ │    Runs 4 audit modules             │  │
│ │    • Technical SEO                  │  │
│ │    • On-Page SEO                    │  │
│ │    • Accessibility (WCAG)           │  │
│ │    • Security                       │  │
│ └─────────────┬───────────────────────┘  │
│               ↓                           │
│ ┌─────────────────────────────────────┐  │
│ │ 4️⃣  REPORT_WRITER                  │  │
│ │    Generates PDF + exports         │  │
│ └──────────────────────────────────────┘  │
└───────────────────────────────────────────┘
    ↓
OUTPUT: seo_report.pdf
    ↓
FINAL SCORE: 0-100
```

---

## 🔍 4 Audit Modules

### 1️⃣ **Technical SEO** (Code + Performance)
- ✅ Heading hierarchy (H1→H2→H3 order)
- ✅ Keyword density analysis
- ✅ Page performance (TTFB)
- ✅ Internal link structure
- ✅ URL format & friendliness
- **Score Impact:** 25%

### 2️⃣ **On-Page SEO** (Content Optimization)
- ✅ Title tag (50-60 chars)
- ✅ Meta description (150-160 chars)
- ✅ H1 tag (unique, relevant)
- ✅ Image alt text
- ✅ Content structure
- **Score Impact:** 25%

### 3️⃣ **Accessibility** (WCAG 2.1)
- ✅ Semantic HTML (<main>, <nav>, etc.)
- ✅ ARIA labels
- ✅ Color contrast
- ✅ Form labels
- ✅ Keyboard navigation
- **Score Impact:** 25%

### 4️⃣ **Security**
- ✅ HTTPS/SSL check
- ✅ Security headers
- ✅ Schema.org validation
- ✅ XSS prevention
- ✅ CSP headers
- **Score Impact:** 25%

---

## 📈 Score Breakdown

```
Overall Score = Average(Technical + OnPage + Accessibility + Security)

Example:
┌────────────────────────────────┐
│ Technical SEO      : 78/100    │
│ On-Page SEO        : 85/100    │
│ Accessibility      : 72/100    │
│ Security           : 90/100    │
├────────────────────────────────┤
│ OVERALL SCORE      : 81/100    │
└────────────────────────────────┘

Interpretation:
90-100: Excellent   ⭐⭐⭐⭐⭐
80-89:  Good        ⭐⭐⭐⭐
70-79:  Fair        ⭐⭐⭐
60-69:  Needs Work  ⭐⭐
< 60:   Poor        ⭐
```

---

## 📁 Key Files

```
seo_checker_agent/
│
├─ run_agent.py              ← Main entry point
├─ agent.py                  ← ReAct loop
├─ requirements.txt          ← Dependencies
│
├─ planner/
│  ├─ planner_agent.py       ← Creates task sequence
│  ├─ executor_agent.py      ← Executes tools
│  ├─ task_plan.csv          ← Execution log
│  └─ validator.py           ← Validates plan
│
├─ tools/
│  ├─ fetch_source.py        ← Downloads HTML
│  ├─ parse_html.py          ← Extracts elements
│  ├─ analyze_seo.py         ← Runs audit (4 modules)
│  ├─ report_writer.py       ← Generates PDF
│  ├─ registry.py            ← Tool registry
│  └─ models.py              ← Data models
│
├─ memory/
│  ├─ ingest.py              ← Load docs to ChromaDB
│  ├─ chroma_db/             ← Vector database
│  └─ seo_docs/              ← SEO knowledge base
│
├─ reports/
│  └─ seo_report.pdf         ← Generated report
│
├─ sample_data/
│  ├─ sample.html            ← Test file
│  └─ sample_repo/           ← Test GitHub data
│
└─ frontend/
   ├─ index.html             ← Web UI
   ├─ app.js                 ← UI logic
   └─ download.js            ← PDF download
```

---

## 🎮 Execution Modes

### **Mode A: Full Pipeline** (Recommended)
```bash
python run_agent.py audit --source <input>
```
✅ Predictable flow
✅ Step-by-step tracking
✅ Error recovery
✅ Task plan visualization

### **Mode B: ReAct Agent** (Flexible)
```bash
python run_agent.py react --source <input>
```
✅ Claude decides order
✅ Adaptive to inputs
✅ Better edge case handling

### **Mode C: Web Server** (Interactive)
```bash
python run_agent.py --serve --port 8765
# Open: http://127.0.0.1:8765
```
✅ **NEW:** Beautiful modern UI with real-time progress
✅ Step-by-step audit visualization
✅ Professional score cards and issue display
✅ Enhanced PDF reports with charts
✅ User-friendly interface (no more raw JSON)

---

## 📊 Data State Flow

```
Input String
    ↓ fetch_source()
    ├─ success: bool
    ├─ content: str (HTML)
    ├─ ttfb_ms: float
    └─ error: str | None
        ↓ parse_html()
        ├─ success: bool
        ├─ data: ParsedSEOData
        │  ├─ title
        │  ├─ meta_description
        │  ├─ headings: list
        │  ├─ links: list
        │  ├─ images: list
        │  └─ structured_data
        └─ error: str | None
            ↓ analyze_seo()
            ├─ success: bool
            ├─ technical_score: int
            ├─ onpage_score: int
            ├─ accessibility_score: int
            ├─ security_score: int
            ├─ overall_score: int
            ├─ issues: list[SEOIssue]
            │  ├─ category
            │  ├─ issue
            │  ├─ severity
            │  └─ suggestion
            └─ error: str | None
                ↓ report_writer()
                ├─ success: bool
                └─ path: str
```

---

## ⚙️ Configuration

### **.env File**
```env
# Required
GROQ_API_KEY=gsk_xxxx

# Optional
GROQ_MODEL=llama3-8b-8192
LOG_LEVEL=INFO
```

### **Environment Variables**
```bash
export GROQ_API_KEY=gsk_xxxx
python run_agent.py audit --source https://example.com
```

---

## 🧪 Testing Commands

```bash
# Test 1: Sample file
python run_agent.py audit --source sample_data/sample.html

# Test 2: Website
python run_agent.py audit --source https://example.com

# Test 3: GitHub repo
python run_agent.py audit --source https://github.com/user/repo

# Test 4: Component only
python -c "from tools.fetch_source import fetch_source; \
          result = fetch_source('https://example.com'); \
          print(f'Success: {result.success}, TTFB: {result.ttfb_ms}ms')"

# Test 5: Check plan
cat planner/task_plan.csv

# Test 6: View report
open reports/seo_report.pdf  # macOS
xdg-open reports/seo_report.pdf  # Linux
```

---

## 🚨 Troubleshooting

| Problem | Solution |
|---------|----------|
| `missing_GROQ_API_KEY` | Add key to `.env` file |
| `fetch_failed` | Check URL accessibility |
| `parse_failed` | Ensure valid HTML format |
| `no_html` | fetch_source didn't return content |
| `report_failed` | Check previous steps in CSV |
| Slow execution | Normal (1-8s depending on URL size) |
| PDF not found | Check `reports/` folder |
| Import errors | Run `pip install -r requirements.txt` |

---

## 📞 Key Metrics

| Metric | Good Range | What It Means |
|--------|-----------|--------------|
| TTFB | < 300ms | Fast server response |
| Content Length | 10KB - 2MB | Page size |
| Links | > 5 | Internal linking |
| Images | > 0 with alt | Visual content |
| Heading Count | 3-10 | Content structure |
| Overall Score | 80-100 | SEO health |

---

## 🔗 Input Types

```
1. Website URL
   python run_agent.py audit --source https://example.com

2. GitHub Repository
   python run_agent.py audit --source https://github.com/user/repo

3. Local File
   python run_agent.py audit --source /path/to/file.html
   python run_agent.py audit --source ./sample_data/sample.html

4. Uploaded HTML (via API)
   curl -X POST http://localhost:8765/audit \
     -d '{"html": "<html>...</html>"}'
```

---

## 📤 Output Formats

```
Primary Output:
  └─ reports/seo_report.pdf
     ├─ Executive Summary
     ├─ Score Chart
     ├─ Issues by Category
     ├─ Recommendations
     └─ Timestamp

Additional Outputs (JSON):
  └─ Via HTTP API /audit endpoint
     └─ Returns: {success, analysis, report_path}
```

---

## 🎓 Learning Path

1. **Understand Flow** → Read [SEO_AGENT_FLOW.md](SEO_AGENT_FLOW.md)
2. **Run Examples** → Follow [TESTING_GUIDE.md](TESTING_GUIDE.md)
3. **Test Components** → Try component tests
4. **Use Web UI** → Start server and experiment
5. **Customize** → Modify audit rules in `tools/analyze_seo.py`

