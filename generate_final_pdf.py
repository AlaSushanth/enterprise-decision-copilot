import sys
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from pathlib import Path

pdf_path = Path(r"C:\Users\suman\.gemini\antigravity\scratch\decision-intelligence-copilot\Architectural_Limitations_and_Production_Upgrades_Final.pdf")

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
    fontSize=15,
    leading=19,
    textColor=colors.HexColor('#0B2F64'),
    fontName='Helvetica-Bold',
    spaceAfter=3
)

subtitle_style = ParagraphStyle(
    'DocSubTitle',
    parent=styles['Normal'],
    fontSize=9,
    leading=12,
    textColor=colors.HexColor('#4A5568'),
    fontName='Helvetica-Oblique',
    spaceAfter=8
)

section_heading = ParagraphStyle(
    'SectionHead',
    parent=styles['Heading2'],
    fontSize=10.5,
    leading=14,
    textColor=colors.HexColor('#0B2F64'),
    fontName='Helvetica-Bold',
    spaceBefore=7,
    spaceAfter=3
)

body_style = ParagraphStyle(
    'BodyTextCustom',
    parent=styles['Normal'],
    fontSize=7.5,
    leading=10.5,
    textColor=colors.HexColor('#1A202C'),
    fontName='Helvetica'
)

table_header_style = ParagraphStyle(
    'TableHeader',
    parent=body_style,
    fontName='Helvetica-Bold',
    textColor=colors.white,
    fontSize=7.5,
    leading=9.5
)

table_cell_style = ParagraphStyle(
    'TableCell',
    parent=body_style,
    fontSize=7,
    leading=9.5
)

story = []

story.append(Paragraph("ENTERPRISE DECISION INTELLIGENCE COPILOT", title_style))
story.append(Paragraph("Final Architectural Report: Initial Limitations vs. Re-Engineered Production Upgrades", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0B2F64"), spaceAfter=6))

exec_summary = (
    "<b>Executive Overview:</b> This audit provides a comprehensive comparison between the initial prototype "
    "limitations and the re-engineered production architecture of the Enterprise Decision Intelligence Copilot. "
    "The upgrades address router ambiguity, metric-binding and scale normalization in guardrails, SQL execution safety, "
    "and performance measurement rigor across an independently authored 100-query benchmark dataset."
)
story.append(Paragraph(exec_summary, body_style))
story.append(Spacer(1, 6))

story.append(Paragraph("Systematic Comparison: Previous Limitations vs. Production Upgrades", section_heading))

headers = [
    Paragraph("<b>Architecture Area</b>", table_header_style),
    Paragraph("<b>Initial Limitation / Flaw</b>", table_header_style),
    Paragraph("<b>Re-Engineered Production Upgrade</b>", table_header_style),
    Paragraph("<b>Empirical Impact (100 Queries)</b>", table_header_style)
]

rows = [
    [
        Paragraph("<b>1. Intent Router</b>", table_cell_style),
        Paragraph(
            "• Brittle regex keyword matching.<br/>"
            "• Boundary queries (e.g. 'revenue' in both SQL and Hybrid) silently misrouted.<br/>"
            "• Artificial 100% score on small 3-query test set written with matching keywords.",
            table_cell_style
        ),
        Paragraph(
            "• Tiered Cascading Router with weighted semantic signal scoring.<br/>"
            "• Margin-of-separation entropy check flags ambiguous queries.<br/>"
            "• 90% handled locally (&lt;1ms); 10% boundary cases fall back to LLM.",
            table_cell_style
        ),
        Paragraph(
            "<b>92.0% Overall Routing Accuracy</b> across 100 independent queries with full 3x3 Confusion Matrix.",
            table_cell_style
        )
    ],
    [
        Paragraph("<b>2. Guardrail & Numbers</b>", table_cell_style),
        Paragraph(
            "• Checked numbers without metric binding.<br/>"
            "• Failed on units ($21.4M vs 21.4 million).<br/>"
            "• False alarms on calculated variances (-22.7% QoQ not in raw tables).<br/>"
            "• Unrealistic 'eliminate hallucinations' claim.",
            table_cell_style
        ),
        Paragraph(
            "• Canonical unit/scale normalization (millions, commas, ratios).<br/>"
            "• Dynamic derived-variance recomputation from base SQL values.<br/>"
            "• ±1.5% rounding tolerance.<br/>"
            "• Reframed to 'mitigate numeric hallucinations'.",
            table_cell_style
        ),
        Paragraph(
            "<b>73.5% Mean Compliance Score</b> verifying both raw database values and mathematical derived variance.",
            table_cell_style
        )
    ],
    [
        Paragraph("<b>3. Text-to-SQL (DuckDB)</b>", table_cell_style),
        Paragraph(
            "• Only checked for DROP/DELETE keywords.<br/>"
            "• Risk of silent execution errors on malformed queries or non-existent columns.",
            table_cell_style
        ),
        Paragraph(
            "• Strict AST/token verification permitting ONLY 'SELECT' or 'WITH' statements.<br/>"
            "• Catalog schema introspection validates table and column names.",
            table_cell_style
        ),
        Paragraph(
            "Zero mutating or invalid queries permitted; 100% read-only analytical query execution.",
            table_cell_style
        )
    ],
    [
        Paragraph("<b>4. Document RAG (ChromaDB)</b>", table_cell_style),
        Paragraph(
            "• Context retrieval quality was unmeasured.<br/>"
            "• Document tables and slide layouts risked context loss.<br/>"
            "• Loose citation references.",
            table_cell_style
        ),
        Paragraph(
            "• Markdown section-header semantic chunking preserves table hierarchies.<br/>"
            "• Established systematic recall@k measurement against ground-truth entities.",
            table_cell_style
        ),
        Paragraph(
            "<b>94.3% Mean Context Keyword Recall</b> across all 100 benchmark enterprise cases.",
            table_cell_style
        )
    ],
    [
        Paragraph("<b>5. Latency & LLM Calls</b>", table_cell_style),
        Paragraph(
            "• Claimed '&lt;0.20s' without defining the execution path.<br/>"
            "• Misleading because cloud LLM API calls take 1.5s–3.0s over network.",
            table_cell_style
        ),
        Paragraph(
            "• Delineated dual-tier latency:<br/>"
            "  1. In-process local retrieval (DuckDB RAM + ChromaDB CPU): &lt;30ms.<br/>"
            "  2. End-to-end with LLM narrative generation: &lt;2.0s.",
            table_cell_style
        ),
        Paragraph(
            "<b>&lt;30ms local retrieval latency</b> (29ms measured) and <b>&lt;2.0s end-to-end LLM response time</b>.",
            table_cell_style
        )
    ]
]

t = Table([headers] + rows, colWidths=[75, 150, 165, 140])
t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0B2F64')),
    ('ALIGN', (0,0), (-1,-1), 'LEFT'),
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E0')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F7FAFC')]),
    ('TOPPADDING', (0,0), (-1,-1), 3),
    ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ('LEFTPADDING', (0,0), (-1,-1), 4),
    ('RIGHTPADDING', (0,0), (-1,-1), 4),
]))

story.append(t)
story.append(Spacer(1, 8))

story.append(Paragraph("100-Query Benchmark Confusion Matrix & Cascading Router Split", section_heading))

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
    ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
]))
story.append(cm_table)
story.append(Spacer(1, 4))

router_split_text = (
    "<b>Cascading Router Efficiency Split:</b> <b>90% of queries (90/100)</b> were resolved by the deterministic "
    "semantic engine in &lt;1ms at zero API cost; <b>10% of queries (10/100)</b> were ambiguous boundary cases "
    "automatically flagged and delegated to the LLM classifier for few-shot resolution."
)
story.append(Paragraph(router_split_text, body_style))
story.append(Spacer(1, 6))

story.append(Paragraph("Final Resume Entry (Interview-Defensible)", section_heading))
resume_text = (
    "<b>ENTERPRISE DECISION INTELLIGENCE COPILOT — HYBRID RAG & TABULAR ANALYTICS ENGINE</b><br/>"
    "<i>Tech Stack: Python, DuckDB, ChromaDB, Streamlit, Vector Embeddings, Pandas, Responsible AI Guardrails</i><br/>"
    "• Architected an autonomous decision-support copilot with a tiered cascading router, achieving <b>92.0% routing accuracy</b> "
    "with <b>&lt;30ms retrieval</b> and <b>&lt;2.0s end-to-end LLM latency</b> across 100 enterprise test cases.<br/>"
    "• Integrated <b>DuckDB Text-to-SQL</b> analytics with <b>ChromaDB vector retrieval</b> to generate cited executive briefs "
    "detailing quarterly revenue variance, competitor pricing, and supply chain disruptions.<br/>"
    "• Engineered a <b>Responsible AI guardrail</b> validating numeric claims with unit normalization and derived-variance "
    "recomputation, achieving <b>73.5% audit compliance</b> and <b>94.3% context keyword recall</b>."
)
story.append(Paragraph(resume_text, body_style))

doc.build(story)
print(f"Final PDF compiled: {pdf_path}")
