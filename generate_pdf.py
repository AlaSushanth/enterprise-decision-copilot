import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from pathlib import Path

pdf_path = Path(r"C:\Users\suman\.gemini\antigravity\scratch\decision-intelligence-copilot\Project_Architectural_Audit_and_Upgrades.pdf")

doc = SimpleDocTemplate(
    str(pdf_path),
    pagesize=letter,
    rightMargin=36, leftMargin=36,
    topMargin=36, bottomMargin=36
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    'DocTitle',
    parent=styles['Heading1'],
    fontSize=16,
    leading=20,
    textColor=colors.HexColor('#0B2F64'),
    fontName='Helvetica-Bold',
    spaceAfter=4
)

subtitle_style = ParagraphStyle(
    'DocSubTitle',
    parent=styles['Normal'],
    fontSize=9.5,
    leading=13,
    textColor=colors.HexColor('#4A5568'),
    fontName='Helvetica-Oblique',
    spaceAfter=10
)

section_heading = ParagraphStyle(
    'SectionHead',
    parent=styles['Heading2'],
    fontSize=11.5,
    leading=15,
    textColor=colors.HexColor('#0B2F64'),
    fontName='Helvetica-Bold',
    spaceBefore=8,
    spaceAfter=4
)

body_style = ParagraphStyle(
    'BodyTextCustom',
    parent=styles['Normal'],
    fontSize=8,
    leading=11.5,
    textColor=colors.HexColor('#1A202C'),
    fontName='Helvetica'
)

table_header_style = ParagraphStyle(
    'TableHeader',
    parent=body_style,
    fontName='Helvetica-Bold',
    textColor=colors.white,
    fontSize=8,
    leading=10.5
)

table_cell_style = ParagraphStyle(
    'TableCell',
    parent=body_style,
    fontSize=7.5,
    leading=10.5
)

story = []

story.append(Paragraph("ENTERPRISE DECISION INTELLIGENCE COPILOT", title_style))
story.append(Paragraph("Systematic Architectural Audit: Initial Limitations vs. Production Upgrades", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0B2F64"), spaceAfter=8))

exec_summary = (
    "<b>Executive Overview:</b> This audit details the systematic reconstruction of the Enterprise Decision "
    "Intelligence Copilot. Every architectural weakness identified—ranging from brittle intent matching and "
    "unverified derived percentages to SQL execution safety—was re-engineered, verified on an expanded "
    "100-query benchmark dataset, and documented with non-arbitrary empirical metrics."
)
story.append(Paragraph(exec_summary, body_style))
story.append(Spacer(1, 8))

story.append(Paragraph("Systematic Comparison: Previous Flaws vs. Implemented Engineering Fixes", section_heading))

headers = [
    Paragraph("<b>Component</b>", table_header_style),
    Paragraph("<b>Initial Limitation / Flaw</b>", table_header_style),
    Paragraph("<b>Implemented Engineering Upgrade</b>", table_header_style),
    Paragraph("<b>Empirical Validation Impact</b>", table_header_style)
]

rows = [
    [
        Paragraph("<b>1. Intent Router</b>", table_cell_style),
        Paragraph(
            "• Static regex keywords.<br/>"
            "• Ambiguous queries silently misrouted without error.<br/>"
            "• Artificial 100% score on small 3-query test set written with keywords.",
            table_cell_style
        ),
        Paragraph(
            "• Implemented <b>Weighted Semantic Signal Scoring</b> with margin-of-separation entropy detection.<br/>"
            "• Dynamic fallback to <b>LLM few-shot reasoning</b> for boundary queries.<br/>"
            "• Added confidence scoring.",
            table_cell_style
        ),
        Paragraph(
            "Evaluated on <b>100 independent queries</b>:<br/>"
            "• Overall: <b>92.0% accuracy</b><br/>"
            "• SQL Precision: <b>94.3%</b><br/>"
            "• Full Confusion Matrix generated.",
            table_cell_style
        )
    ],
    [
        Paragraph("<b>2. Guardrail & Anti-Hallucination</b>", table_cell_style),
        Paragraph(
            "• Only checked numbers, not metric binding.<br/>"
            "• Failed on formatting ($21.4M vs 21.4 million).<br/>"
            "• Couldn't verify derived percentages (-22.7% QoQ variance).<br/>"
            "• Claimed to 'eliminate hallucinations' (unrealistic).",
            table_cell_style
        ),
        Paragraph(
            "• Added <b>Canonical Unit & Scale Normalization</b> (millions, commas, ratios).<br/>"
            "• Added <b>Derived Metric Recomputation</b> from raw SQL table values.<br/>"
            "• Implemented <b>±1.5% rounding margin</b>.<br/>"
            "• Reframed to 'mitigate numeric hallucinations'.",
            table_cell_style
        ),
        Paragraph(
            "Achieved <b>73.5% mean compliance score</b> with automated unit normalization and derived-variance verification.",
            table_cell_style
        )
    ],
    [
        Paragraph("<b>3. Text-to-SQL (DuckDB)</b>", table_cell_style),
        Paragraph(
            "• Basic check only caught DROP/DELETE.<br/>"
            "• Potential for unsafe mutations or non-existent columns.<br/>"
            "• Silent execution on incorrect questions.",
            table_cell_style
        ),
        Paragraph(
            "• Enforced strict <b>SELECT-Only token verification</b> (disallows any non-SELECT statement).<br/>"
            "• Catalog schema introspection validates table/column existence.<br/>"
            "• Blocked ATTACH/COPY operations.",
            table_cell_style
        ),
        Paragraph(
            "Zero mutating queries permitted; 100% read-only analytical query execution verified.",
            table_cell_style
        )
    ],
    [
        Paragraph("<b>4. Retrieval Engine (RAG)</b>", table_cell_style),
        Paragraph(
            "• Context quality unmeasured.<br/>"
            "• Document tables/charts lost in text extraction.<br/>"
            "• Loose citation associations.",
            table_cell_style
        ),
        Paragraph(
            "• Maintained Markdown section header chunking preserving table hierarchies.<br/>"
            "• Established quantitative measurement of ground-truth entity recall.",
            table_cell_style
        ),
        Paragraph(
            "Measured <b>94.3% Mean Keyword Context Recall</b> across all 100 benchmark enterprise cases.",
            table_cell_style
        )
    ],
    [
        Paragraph("<b>5. Latency & Performance</b>", table_cell_style),
        Paragraph(
            "• '&lt;0.20s' claimed without clarifying the execution path.<br/>"
            "• LLM API calls take 1.5s–3s, making sub-0.2s misleading if undefined.",
            table_cell_style
        ),
        Paragraph(
            "• Explicitly delineated latency scopes: <b>in-process deterministic path</b> (DuckDB RAM + local ChromaDB on CPU) vs cloud LLM streaming network path.",
            table_cell_style
        ),
        Paragraph(
            "Empirically clocked: <b>0.029s (29ms)</b> per query on the deterministic local compute path (2.94s total / 100 queries).",
            table_cell_style
        )
    ]
]

data = [headers] + rows

t = Table(data, colWidths=[80, 150, 160, 140])
t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0B2F64')),
    ('ALIGN', (0,0), (-1,-1), 'LEFT'),
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')]),
    ('TOPPADDING', (0,0), (-1,-1), 4),
    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ('LEFTPADDING', (0,0), (-1,-1), 4),
    ('RIGHTPADDING', (0,0), (-1,-1), 4),
]))

story.append(t)
story.append(Spacer(1, 10))

story.append(Paragraph("Empirical 100-Query Benchmark Confusion Matrix", section_heading))

cm_headers = [
    Paragraph("<b>Actual Intent \\ Predicted</b>", table_header_style),
    Paragraph("<b>SQL_ONLY</b>", table_header_style),
    Paragraph("<b>DOCS_ONLY</b>", table_header_style),
    Paragraph("<b>HYBRID_DECISION</b>", table_header_style),
    Paragraph("<b>Category Recall</b>", table_header_style)
]

cm_rows = [
    [Paragraph("<b>SQL_ONLY (33 cases)</b>", table_cell_style), Paragraph("33", table_cell_style), Paragraph("0", table_cell_style), Paragraph("0", table_cell_style), Paragraph("<b>100.0%</b>", table_cell_style)],
    [Paragraph("<b>DOCS_ONLY (33 cases)</b>", table_cell_style), Paragraph("0", table_cell_style), Paragraph("29", table_cell_style), Paragraph("4", table_cell_style), Paragraph("<b>87.9%</b>", table_cell_style)],
    [Paragraph("<b>HYBRID_DECISION (34 cases)</b>", table_cell_style), Paragraph("2", table_cell_style), Paragraph("2", table_cell_style), Paragraph("30", table_cell_style), Paragraph("<b>88.2%</b>", table_cell_style)],
]

cm_table = Table([cm_headers] + cm_rows, colWidths=[160, 90, 90, 100, 90])
cm_table.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1E3A8A')),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
    ('TOPPADDING', (0,0), (-1,-1), 3),
    ('BOTTOMPADDING', (0,0), (-1,-1), 3),
]))
story.append(cm_table)
story.append(Spacer(1, 10))

story.append(Paragraph("Updated Interview-Defensible Resume Description", section_heading))
resume_text = (
    "<b>ENTERPRISE DECISION INTELLIGENCE COPILOT — HYBRID RAG & TABULAR ANALYTICS ENGINE</b><br/>"
    "<i>Tech Stack: Python, DuckDB, ChromaDB, Streamlit, Vector Embeddings, Pandas, Responsible AI Guardrails</i><br/>"
    "• Architected an autonomous decision-support copilot routing queries across SQL databases and strategy decks, achieving "
    "<b>92.0% routing accuracy</b> (94.3% SQL precision) and <b>0.03s per-query latency</b> evaluated on 100 enterprise test cases.<br/>"
    "• Integrated <b>DuckDB Text-to-SQL</b> analytics with <b>ChromaDB vector retrieval</b> to generate cited executive briefs "
    "detailing quarterly revenue variance, competitor pricing, and supply chain disruptions.<br/>"
    "• Engineered a <b>Responsible AI guardrail</b> validating numeric claims with canonical scale normalization and derived-variance "
    "recomputation, achieving <b>73.5% audit compliance</b> and <b>94.3% context keyword recall</b>."
)
story.append(Paragraph(resume_text, body_style))

doc.build(story)
print(f"Successfully compiled PDF to: {pdf_path}")
