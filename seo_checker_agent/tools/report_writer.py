from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, Flowable
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.widgets.markers import makeMarker

from memory.retrieve import retrieve_for_query
from tools.models import ReportResult, SEOAnalysisResult, SEOIssue


ROOT = Path(__file__).resolve().parent.parent
REPORT_PATH = ROOT / "reports" / "seo_report.pdf"


class ScoreChart(Flowable):
    def __init__(self, analysis):
        Flowable.__init__(self)
        self.analysis = analysis
        self.width = 6 * inch
        self.height = 3 * inch

    def draw(self):
        # Create a bar chart for scores
        drawing = Drawing(self.width, self.height)

        bc = VerticalBarChart()
        bc.x = 50
        bc.y = 50
        bc.height = 150
        bc.width = 300
        bc.data = [[
            self.analysis.technical_score,
            self.analysis.onpage_score,
            self.analysis.accessibility_score,
            self.analysis.security_score
        ]]
        bc.strokeColor = colors.black
        bc.valueAxis.valueMin = 0
        bc.valueAxis.valueMax = 100
        bc.valueAxis.valueStep = 20
        bc.categoryAxis.labels.boxAnchor = 'ne'
        bc.categoryAxis.labels.dx = 8
        bc.categoryAxis.labels.dy = -2
        bc.categoryAxis.labels.angle = 30
        bc.categoryAxis.categoryNames = ['Technical', 'On-Page', 'Accessibility', 'Security']
        bc.groupSpacing = 10
        bc.barSpacing = 2

        # Color the bars
        bc.bars[0].fillColor = colors.blue
        bc.bars[1].fillColor = colors.green
        bc.bars[2].fillColor = colors.orange
        bc.bars[3].fillColor = colors.purple

        drawing.add(bc)
        drawing.drawOn(self.canv, 0, 0)


def _analysis_from_input(analysis_result: SEOAnalysisResult | dict[str, Any]) -> SEOAnalysisResult:
    if isinstance(analysis_result, SEOAnalysisResult):
        return analysis_result
    return SEOAnalysisResult.model_validate(analysis_result)


def report_writer(analysis_result: SEOAnalysisResult | dict[str, Any]) -> ReportResult:
    try:
        analysis = _analysis_from_input(analysis_result)
    except Exception as e:
        return ReportResult(success=False, error=f"invalid_analysis:{e}")

    if not analysis.success:
        return ReportResult(success=False, error=analysis.error or "analysis_not_successful")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Create the PDF document
    doc = SimpleDocTemplate(str(REPORT_PATH), pagesize=letter)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        spaceAfter=30,
        alignment=1,  # Center
        textColor=colors.HexColor('#2D3748')
    )

    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=18,
        spaceAfter=20,
        textColor=colors.HexColor('#4A5568')
    )

    score_style = ParagraphStyle(
        'ScoreStyle',
        parent=styles['Normal'],
        fontSize=16,
        alignment=1,
        textColor=colors.HexColor('#2D3748'),
        fontName='Helvetica-Bold'
    )

    issue_title_style = ParagraphStyle(
        'IssueTitle',
        parent=styles['Heading3'],
        fontSize=14,
        spaceAfter=10,
        textColor=colors.HexColor('#E53E3E')
    )

    issue_desc_style = ParagraphStyle(
        'IssueDesc',
        parent=styles['Normal'],
        fontSize=11,
        spaceAfter=5
    )

    suggestion_style = ParagraphStyle(
        'Suggestion',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#38A169'),
        leftIndent=20
    )

    # Build the PDF content
    content = []

    # Title page
    content.append(Paragraph("SEO Audit Report", title_style))
    content.append(Spacer(1, 0.5 * inch))

    # Overall score
    overall_score_color = _get_score_color(analysis.overall_score)
    content.append(Paragraph(f"Overall SEO Score: <font color='{overall_score_color}'>{analysis.overall_score}/100</font>", score_style))
    content.append(Spacer(1, 0.3 * inch))

    # Score breakdown table
    score_data = [
        ['Category', 'Score', 'Status'],
        ['Technical SEO', f"{analysis.technical_score}/100", _get_score_status(analysis.technical_score)],
        ['On-Page SEO', f"{analysis.onpage_score}/100", _get_score_status(analysis.onpage_score)],
        ['Accessibility', f"{analysis.accessibility_score}/100", _get_score_status(analysis.accessibility_score)],
        ['Security', f"{analysis.security_score}/100", _get_score_status(analysis.security_score)],
    ]

    score_table = Table(score_data, colWidths=[2*inch, 1.5*inch, 2*inch])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#EDF2F7')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#2D3748')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F7FAFC')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E2E8F0')),
    ]))
    content.append(score_table)
    content.append(Spacer(1, 0.5 * inch))

    # Score chart
    content.append(Paragraph("Score Visualization", subtitle_style))
    content.append(ScoreChart(analysis))
    content.append(Spacer(1, 0.5 * inch))

    # Issues section
    if analysis.issues:
        content.append(PageBreak())
        content.append(Paragraph("Issues Found", subtitle_style))

        for issue in analysis.issues:
            issue_color = _get_issue_color(issue.severity)
            content.append(Paragraph(f"{issue.category}: {issue.issue}", issue_title_style))
            content.append(Paragraph(f"Severity: {issue.severity}", issue_desc_style))
            content.append(Paragraph(f"Suggestion: {issue.suggestion}", suggestion_style))
            content.append(Spacer(1, 0.2 * inch))
    else:
        content.append(Paragraph("No Issues Found", subtitle_style))
        content.append(Paragraph("Congratulations! Your website passed all SEO checks.", styles['Normal']))

    # RAG recommendations
    query = " ".join(
        [i.issue for i in analysis.issues[:8]]
        + [f"scores technical {analysis.technical_score} onpage {analysis.onpage_score}"]
    )
    rag = retrieve_for_query(query, n_results=6)

    if rag.chunks:
        content.append(PageBreak())
        content.append(Paragraph("AI-Powered Recommendations", subtitle_style))

        for i, ch in enumerate(rag.chunks):
            src = rag.sources[i] if i < len(rag.sources) else ""
            sim = rag.similarities[i] if i < len(rag.similarities) else 0.0

            content.append(Paragraph(f"Source: {src} (Relevance: {sim:.1%})", styles['Heading4']))
            content.append(Paragraph(ch[:500] + "..." if len(ch) > 500 else ch, styles['Normal']))
            content.append(Spacer(1, 0.2 * inch))

    if rag.warning:
        content.append(Paragraph(f"Note: {rag.warning}", styles['Italic']))

    # Build the PDF
    doc.build(content)

    return ReportResult(success=True, report_path=str(REPORT_PATH))


def _get_score_color(score: int) -> str:
    if score >= 90:
        return '#38A169'  # Green
    elif score >= 70:
        return '#D69E2E'  # Yellow
    elif score >= 50:
        return '#DD6B20'  # Orange
    else:
        return '#E53E3E'  # Red


def _get_score_status(score: int) -> str:
    if score >= 90:
        return "Excellent"
    elif score >= 80:
        return "Good"
    elif score >= 70:
        return "Fair"
    elif score >= 60:
        return "Needs Work"
    else:
        return "Poor"


def _get_issue_color(severity: str) -> str:
    severity_map = {
        'Critical': '#E53E3E',
        'Warning': '#D69E2E',
        'Info': '#3182CE'
    }
    return severity_map.get(severity, '#3182CE')
