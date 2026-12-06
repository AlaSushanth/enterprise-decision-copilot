# Enterprise Decision Intelligence Copilot
### Hybrid Agentic RAG & Tabular Analytics for High-Stakes Business Strategy

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![DuckDB](https://img.shields.io/badge/Database-DuckDB-yellow.svg)](https://duckdb.org/)
[![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-purple.svg)](https://www.trychroma.com/)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-red.svg)](https://streamlit.io/)
[![Responsible AI](https://img.shields.io/badge/AI-Groundedness%20%26%20Guardrails-green.svg)]()

---

## 📌 Executive Overview
In enterprise decision analytics and consulting (e.g., ZS Associates, McKinsey, Big Tech), strategic decisions require analyzing both:
1. **Quantitative Structured Metrics:** Sales volumes, margins, marketing spend, and targets stored in analytical databases.
2. **Qualitative Unstructured Context:** Market research decks, competitor intelligence briefs, supply chain audit logs, and regulatory filings.

Traditional BI dashboards show *what happened* (numbers) without explaining *why*. Traditional RAG systems summarize PDFs without grounding in real database metrics.

**Enterprise Decision Intelligence Copilot** bridges this divide by routing complex strategic questions across SQL engines and vector stores to deliver cited, hallucination-checked **Executive Decision Briefs**.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    UserQuery["User Strategic Business Inquiry"] --> Router["Agentic Intent Router (Weighted + LLM Fallback)"]
    
    Router -->|"Structured Quantitative Inquiry"| TextToSQL["Schema-Validated Text-to-SQL"]
    Router -->|"Qualitative Report Inquiry"| HybridRAG["Hybrid Vector + Keyword RAG"]
    Router -->|"Multi-dimensional Inquiry"| HybridOrch["Parallel Hybrid Orchestrator"]
    
    TextToSQL --> DuckDB[("DuckDB Columnar Store")]
    HybridRAG --> ChromaDB[("ChromaDB Vector Store")]
    
    DuckDB --> Synthesizer["Decision Synthesis Engine (Gemini / Local)"]
    ChromaDB --> Synthesizer
    
    Synthesizer --> Guardrails["Responsible AI & Groundedness Layer"]
    Guardrails --> Output["Executive Decision Brief + Interactive Visuals + Citations"]
```

---

## ✨ Key Features & Technical Innovations

* **Cascading Intent Router:** Routes high-confidence queries via weighted semantic scoring (`90%` local, `<1ms`) and delegates ambiguous boundary cases (`10%`) to Gemini LLM reasoning.
* **Schema-Validated Text-to-SQL (DuckDB):** Enforces strict `SELECT`/`WITH`-only execution, blocks mutating/I/O operations, and validates table/column binding via `EXPLAIN` prior to execution.
* **Hybrid Context-Aware RAG:** Markdown-header semantic chunking coupled with ChromaDB vector search to preserve business context.
* **Responsible AI & Citation Guardrail:** Normalizes scales/currencies (`$21.4M`, `21,400,000`), recomputes derived variances (QoQ `%` drops, totals, gaps) within a `±1.5%` tolerance, and enforces explicit `[Source: ...]` citations.
* **Dual Benchmark Suite (`src/evaluate.py`):** Evaluates both the 100-query local in-process pipeline and a 15-query stratified live Gemini API benchmark (`gemini-3.5-flash-lite`).

---

## 📁 Repository Structure

```text
decision-intelligence-copilot/
├── data/
│   ├── database/
│   │   ├── seed_data.py                # Enterprise dataset generator
│   │   └── enterprise_analytics.duckdb # DuckDB database file
│   └── documents/                      # Strategic reports & competitor briefs
│       ├── Q3_Commercial_Performance_Review.md
│       ├── Competitor_Pricing_and_Market_Dynamics.md
│       └── Supply_Chain_and_Regulatory_Strategy.md
├── src/
│   ├── config.py                       # System configuration, SSL & Gemini client
│   ├── database_engine.py              # Schema-validated DuckDB Text-to-SQL
│   ├── rag_engine.py                   # ChromaDB vector retrieval & hybrid search
│   ├── router.py                       # Cascading weighted + LLM intent router
│   ├── guardrails.py                   # Responsible AI & derived-metric auditor
│   ├── decision_synthesizer.py         # Parallel retrieval & brief generation
│   └── evaluate.py                     # 100-query local + 15-query live LLM benchmark
├── app.py                              # Interactive Streamlit dashboard
├── requirements.txt                    # Project dependencies
└── README.md                           # Technical documentation
```

---

## 📊 Benchmark Evaluation

To quantitatively evaluate the system across both local deterministic execution and live cloud LLM inference, `src/evaluate.py` runs two reproducible benchmarks:

### 1. 100-Query Local In-Process Pipeline (`use_llm=False`)
Evaluated across **100 independently authored enterprise queries** (33 SQL-only, 33 Document-only, 34 Hybrid-Decision).

```text
Actual / Predicted   | SQL_ONLY     | DOCS_ONLY    | HYBRID_DECISION 
---------------------------------------------------------------------
SQL_ONLY             | 33           | 0            | 0            | 
DOCS_ONLY            | 0            | 29           | 4            | 
HYBRID_DECISION      | 2            | 2            | 30           | 
```

| Metric | Score | Evaluation Target / Methodology |
| :--- | :---: | :--- |
| **Overall Routing Accuracy** | **92.0%** | Classified 92/100 queries correctly across `SQL_ONLY`, `DOCS_ONLY`, and `HYBRID_DECISION`. |
| **Mean Keyword Context Recall** | **94.3%** | Macro-average recall of ground-truth business entities in retrieved context. |
| **Mean Responsible AI Compliance** | **85.8%** | Guardrail audit verifying DuckDB metrics, derived variances, and source citations. |
| **Mean Local Pipeline Latency** | **0.024s** | In-process execution per query (`2.37s` total across 100 queries; Retrieval+SQL=`0.021s`). |

### 2. 15-Query Stratified Live Gemini API Benchmark (`use_llm=True`, `gemini-3.5-flash-lite`)
Evaluated across **15 stratified queries** (5 SQL, 5 Docs, 5 Hybrid, including ambiguous edge cases) with live Gemini routing fallback (`4/15` ambiguous cases), live LLM Text-to-SQL (`10/10`), and live LLM synthesis (`15/15`).

| Metric | Live Gemini Score | Stage Latency Breakdown |
| :--- | :---: | :--- |
| **Routing Intent Accuracy** | **100.0% (15/15)** | LLM fallback resolved ambiguous boundary cases (`DOC-14`, `DOC-26`, `HYB-12`, `HYB-18`). |
| **Mean Keyword Context Recall** | **100.0%** | Ground-truth business entities preserved across all 15 synthesized briefs. |
| **Mean Responsible AI Compliance** | **92.2%** | 100% compliance on all 5 Hybrid briefs; automated numeric & citation checks. |
| **Mean End-to-End LLM Latency** | **5.16s** | Retrieval + LLM Text-to-SQL = `1.03s`; LLM Synthesis = `3.95s` (`0.024s` local-only). |

```bash
# Run 100-query local benchmark
python src/evaluate.py

# Run 100-query local + 15-query live Gemini API benchmark (requires GEMINI_API_KEY in .env)
python src/evaluate.py --live
```

---

## 🚀 Quickstart Guide

### 1. Installation
```bash
git clone https://github.com/AlaSushanth/enterprise-decision-copilot.git
cd enterprise-decision-copilot
pip install -r requirements.txt
```

### 2. Run the Benchmark Suite
```bash
python src/evaluate.py
```

### 3. Launch the Executive Dashboard
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 💼 Resume Ready Description

**ENTERPRISE DECISION INTELLIGENCE COPILOT — HYBRID RAG & TABULAR ANALYTICS ENGINE** • [GitHub](https://github.com/AlaSushanth/enterprise-decision-copilot)  
*Tech Stack: Python, DuckDB, ChromaDB, Gemini API, Streamlit, Pandas, Responsible AI Guardrails*

* Built a hybrid RAG copilot routing queries across SQL tables and strategy reports, achieving **92.0% routing accuracy** across 100 local test queries (**100% on 15 live Gemini queries**) at **24ms local** / **5.16s end-to-end LLM latency**.
* Integrated schema-validated **DuckDB Text-to-SQL** (`SELECT`-only + `EXPLAIN` binding) with **ChromaDB vector retrieval** to generate cited executive briefs on revenue variance, competitor pricing, and supply chain risks.
* Engineered a **Responsible AI guardrail** with unit normalization and derived-variance recomputation, achieving **85.8% offline** and **92.2% live Gemini compliance** alongside **94.3%–100% context keyword recall**.
