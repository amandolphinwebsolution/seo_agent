# SEO Agent - Testing & Debugging Guide

## 🧪 Testing Strategies

### **Test 1: Component Testing** (Test individual tools)

#### Test fetch_source
```python
# In Python shell or script
from tools.fetch_source import fetch_source

# Test with URL
result = fetch_source("https://example.com")
print(f"Success: {result.success}")
print(f"TTFB: {result.ttfb_ms}ms")
print(f"Content length: {len(result.content)} bytes")
```

#### Test parse_html
```python
from tools.parse_html import parse_html

html = """
<html>
<head>
    <title>Example Page</title>
    <meta name="description" content="This is example">
</head>
<body>
    <h1>Main Heading</h1>
    <p>Content here</p>
    <img src="test.jpg" alt="test image">
</body>
</html>
"""

result = parse_html(html, base_url="https://example.com")
print(f"Title: {result.data.title}")
print(f"Headings: {result.data.headings}")
print(f"Images: {result.data.images}")
```

#### Test analyze_seo
```python
from tools.parse_html import parse_html
from tools.analyze_seo import analyze_seo

# First parse HTML
parsed = parse_html(html, base_url="https://example.com")

# Then analyze
result = analyze_seo(
    parsed.data.model_dump(),
    raw_html=html,
    ttfb_ms=500
)

print(f"Overall Score: {result.overall_score}/100")
print(f"Issues: {len(result.issues)}")
for issue in result.issues:
    print(f"  [{issue.severity}] {issue.category}: {issue.issue}")
```

#### Test report_writer
```python
from tools.report_writer import report_writer

result = report_writer(analysis_result.model_dump())
print(f"Report generated: {result.success}")
print(f"Path: reports/seo_report.pdf")
```

---

### **Test 2: Full Pipeline Testing** (End-to-end)

#### Test with Sample Data
```bash
cd seo_checker_agent
python run_agent.py audit --source sample_data/sample.html
```

#### Test with Local File
```bash
python run_agent.py audit --source /path/to/your/file.html
```

#### Test with Website
```bash
python run_agent.py audit --source https://example.com
```

#### Test with GitHub Repo
```bash
python run_agent.py audit --source https://github.com/user/repo
```

---

### **Test 3: Check Execution Progress**

**View task plan status:**
```bash
cat seo_checker_agent/planner/task_plan.csv
```

**Expected output:**
```
step,action,tool,status
1,Fetch source,fetch_source,Done
2,Parse HTML,parse_html,Done
3,Analyze SEO,analyze_seo,Done
4,Write Report,report_writer,Done
```

---

### **Test 4: Verify Report Generation**

```bash
# Check if PDF exists
ls -lh seo_checker_agent/reports/seo_report.pdf

# View PDF
open seo_checker_agent/reports/seo_report.pdf  # macOS
# or
xdg-open seo_checker_agent/reports/seo_report.pdf  # Linux
```

---

### **Test 5: Test Web Server**

```bash
# Start server
python run_agent.py --serve --port 8765

# In another terminal, submit a request
curl -X POST http://localhost:8765/audit \
  -H "Content-Type: application/json" \
  -d '{"source": "https://example.com"}'

# Or use the web interface at http://127.0.0.1:8765
```

---

## 🔍 Debugging Checklist

### Before Running:
- [ ] `.env` file exists with `GROQ_API_KEY`
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Python 3.9+ installed
- [ ] Network access available (for URLs)

### During Execution:
- [ ] Check `task_plan.csv` status
- [ ] Look for error messages in console
- [ ] Check `reports/` folder for PDF

### After Execution:
- [ ] PDF file exists: `reports/seo_report.pdf`
- [ ] CSV shows all steps "Done"
- [ ] Review score breakdown in report

---

## 📊 Debugging Individual Errors

### Error: "missing_GROQ_API_KEY"
```
Solution: Add GROQ_API_KEY to .env file
GROQ_API_KEY=gsk_...
```

### Error: "fetch_failed"
```
Solution: Check if URL is valid
python run_agent.py audit --source https://example.com

# If GitHub repo fails, try full URL:
python run_agent.py audit --source https://github.com/username/repo
```

### Error: "parse_failed"
```
Solution: Check HTML format
# Test with valid HTML:
python run_agent.py audit --source sample_data/sample.html
```

### Error: "no_html"
```
Solution: fetch_source didn't return content
# Check:
1. Internet connection
2. URL is accessible
3. File path is correct
```

### Error: "report_failed"
```
Solution: Analysis didn't complete
# Check previous steps in task_plan.csv
# Ensure all previous steps show "Done"
```

---

## 🔄 Tracing Execution Step-by-Step

### **Manual Trace (Full Pipeline)**

```python
from pathlib import Path
from planner.planner_agent import run_planner, write_plan_to_csv
from planner.executor_agent import execute_plan
from memory.ingest import ensure_collection_ingested

# Step 0: Ensure SEO docs are loaded
ensure_collection_ingested()

# Step 1: Create plan
user_input = "Create an SEO audit plan for https://example.com"
plan = run_planner(user_input)
print("Plan created:")
for step in plan:
    print(f"  Step {step['step']}: {step['action']} ({step['tool']})")

# Step 2: Write plan to CSV
write_plan_to_csv(plan)
print("Plan written to task_plan.csv")

# Step 3: Execute plan
result = execute_plan("https://example.com")
print(f"Execution complete: {result['success']}")
if result.get('analysis'):
    print(f"Overall score: {result['analysis'].get('overall_score')}/100")
```

---

## 📈 Performance Analysis

### Check TTFB (Time to First Byte)

```python
from tools.fetch_source import fetch_source

result = fetch_source("https://example.com")
print(f"TTFB: {result.ttfb_ms}ms")

# Interpretation:
# < 100ms    : Excellent
# 100-300ms  : Good
# 300-1000ms : Acceptable
# > 1000ms   : Slow
```

---

## 🧩 Testing the ReAct Loop

```bash
# Test ReAct mode (Claude decides tool order)
python run_agent.py react --source https://example.com

# Compare with Full Pipeline
python run_agent.py audit --source https://example.com
```

---

## 🎯 Sample Test Cases

### **Test Case 1: Basic Website**
```bash
python run_agent.py audit --source https://www.google.com
# Expected: High scores (well-optimized site)
```

### **Test Case 2: Local HTML**
```bash
python run_agent.py audit --source sample_data/sample.html
# Expected: Mixed scores (sample file has intentional issues)
```

### **Test Case 3: GitHub Repo**
```bash
python run_agent.py audit --source https://github.com/torvalds/linux
# Expected: Reads README.md, analyzes documentation
```

### **Test Case 4: Minimal HTML**
```bash
cat > /tmp/minimal.html << 'EOF'
<html>
<head><title>Test</title></head>
<body><h1>Hello</h1></body>
</html>
EOF

python run_agent.py audit --source /tmp/minimal.html
# Expected: Issues for missing meta tags, description, etc.
```

---

## 📋 Validation Checklist

After each run, verify:

- [ ] `task_plan.csv` has all "Done" status
- [ ] `reports/seo_report.pdf` exists and has content
- [ ] Score breakdown shows all 4 categories (Technical, On-Page, Accessibility, Security)
- [ ] Issues list has specific items with suggestions
- [ ] TTFB metric is captured (if URL source)
- [ ] Overall score is between 0-100

---

## 🚀 Quick Command Reference

```bash
# Test individual component
python -c "from tools.fetch_source import fetch_source; print(fetch_source('https://example.com').success)"

# Run full audit
python run_agent.py audit --source https://example.com

# Run ReAct agent
python run_agent.py react --source https://example.com

# Start web server
python run_agent.py --serve --port 8765

# View report status
cat planner/task_plan.csv

# List generated reports
ls -lah reports/

# Check ChromaDB status
ls -lah memory/chroma_db/
```

---

## 🐛 Common Issues & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| ImportError: No module | Missing dependency | `pip install -r requirements.txt` |
| Connection timeout | Network issue | Check internet, try different URL |
| PDF not generated | analyze_seo failed | Check previous steps in CSV |
| Score is 0/100 | No content parsed | Verify HTML format is valid |
| Slow execution | Network latency | Expected for remote URLs (1-5s) |
| API key error | Missing .env | Create `.env` with GROQ_API_KEY |

