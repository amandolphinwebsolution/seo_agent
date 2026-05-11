from tools.fetch_source import fetch_source
from tools.parse_html import parse_html
from tools.analyze_seo import analyze_seo
from tools.report_writer import report_writer

TOOL_REGISTRY = {
    "fetch_source": fetch_source,
    "parse_html": parse_html,
    "analyze_seo": analyze_seo,
    "report_writer": report_writer,
}
