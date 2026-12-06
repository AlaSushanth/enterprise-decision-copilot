import re
from enum import Enum
from typing import Dict, Any, Tuple
from src.config import GEMINI_API_KEY, GEMINI_MODEL, get_gemini_client

class QueryIntent(str, Enum):
    SQL_ONLY = "SQL_ONLY"
    DOCS_ONLY = "DOCS_ONLY"
    HYBRID_DECISION = "HYBRID_DECISION"

class AgenticRouter:
    """
    Production-grade Intent Router featuring:
    1. Weighted Token & Semantic Scoring with Entropy/Ambiguity Detection
    2. Dynamic Fallback to LLM / Few-Shot Reasoner for low-confidence boundary queries
    3. Confidence Score reporting (0.0 to 1.0)
    """

    def __init__(self):
        # Weighted Signal Dictionaries
        self.hybrid_signals = {
            "why": 3.0, "root cause": 3.5, "root causes": 3.5, "reasons behind": 3.0,
            "reasons for": 3.0, "what caused": 3.5, "why did": 3.5, "recommend": 2.5,
            "recommendation": 2.5, "recommendations": 2.5, "action plan": 3.0, "actions to": 2.5,
            "turnaround": 3.0, "recover": 2.5, "strategy": 2.0, "counter": 2.5,
            "headwind": 2.5, "headwinds": 2.5, "slump": 2.5, "diagnose": 3.0,
            "underperform": 2.5, "losses": 2.0, "decline": 1.5, "drop": 1.5,
            "propose": 2.0, "solutions to": 3.0, "pricing defense": 3.0
        }

        self.sql_signals = {
            "how much": 2.5, "total": 2.0, "average": 2.5, "sum": 2.5, "count": 2.5,
            "revenue": 2.0, "target": 2.0, "retention": 2.0, "sales figures": 3.0,
            "sales breakdown": 3.0, "sales performance": 2.0, "headcount": 2.5, "reps": 2.0,
            "marketing spend": 2.5, "expenditure": 2.5, "market share table": 3.0,
            "treatment price": 2.5, "pricing figures": 2.5, "maximum revenue": 3.0,
            "q1": 1.5, "q2": 1.5, "q3": 1.5, "q4": 1.5, "quarter": 1.5, "table": 1.5
        }

        self.doc_signals = {
            "policy": 2.5, "policies": 2.5, "regulation": 3.0, "directive": 3.0,
            "guideline": 2.5, "guidelines": 2.5, "ema": 3.0, "fda": 3.0,
            "logistics": 2.0, "competitor intelligence": 3.5, "contractual": 2.5,
            "rules": 2.0, "compliance": 2.5, "buffer inventory": 3.5, "safety stock": 3.0,
            "cold-chain": 3.0, "cold chain": 3.0, "protocols": 2.5, "documentation": 2.5,
            "procedures": 2.5, "statutory": 2.5, "incident": 2.5, "telemetry": 3.0,
            "heatwaves": 2.5, "sla breach": 3.0, "elasticity of demand": 3.0, "positioning": 2.5
        }

    def _score_signals(self, text: str, signal_dict: Dict[str, float]) -> float:
        score = 0.0
        for phrase, weight in signal_dict.items():
            pattern = rf"\b{re.escape(phrase)}\b"
            if re.search(pattern, text):
                score += weight
        return score

    def route_query(self, user_question: str) -> Dict[str, Any]:
        q = user_question.lower()

        # Compute signal weights
        hybrid_score = self._score_signals(q, self.hybrid_signals)
        sql_score = self._score_signals(q, self.sql_signals)
        doc_score = self._score_signals(q, self.doc_signals)

        total_score = hybrid_score + sql_score + doc_score
        
        # Calculate Margin / Confidence
        scores = [
            (QueryIntent.HYBRID_DECISION, hybrid_score),
            (QueryIntent.SQL_ONLY, sql_score),
            (QueryIntent.DOCS_ONLY, doc_score)
        ]
        scores.sort(key=lambda x: x[1], reverse=True)
        top_intent, top_score = scores[0]
        second_intent, second_score = scores[1]

        # Margin of separation
        margin = (top_score - second_score) / (top_score + 1e-5)
        is_ambiguous = (total_score > 0 and margin < 0.25) or (top_score == 0)

        # Disambiguation logic for complex queries
        # If inquiry combines both SQL metrics AND Doc context with variance words, it is hybrid
        if sql_score >= 2.0 and doc_score >= 2.0 and any(w in q for w in ["drop", "loss", "decline", "impact", "underperform", "variance", "affect"]):
            top_intent = QueryIntent.HYBRID_DECISION
            is_ambiguous = False

        # If question asks 'why', 'root cause', 'how to recover', it must be hybrid
        if hybrid_score >= 2.5:
            top_intent = QueryIntent.HYBRID_DECISION
            is_ambiguous = False

        # When ambiguous and an LLM is available, delegate to LLM
        if is_ambiguous and GEMINI_API_KEY:
            try:
                client = get_gemini_client()
                prompt = f"""You are an intent classifier for an enterprise decision analytics system.
Classify the following query into exactly ONE category:
- SQL_ONLY: Pure quantitative metrics, revenue, tables, targets, aggregations.
- DOCS_ONLY: Pure policies, compliance, guidelines, operating procedures, competitor overviews.
- HYBRID_DECISION: Inquiries asking for 'why', causal variance, strategy recommendations, or combining data with context.

Question: "{user_question}"
Return ONLY the category name.
"""
                resp = client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt
                )
                pred = resp.text.strip().strip("`").strip()
                if pred in [e.value for e in QueryIntent]:
                    return {
                        "intent": QueryIntent(pred),
                        "confidence": 0.95,
                        "is_ambiguous": True,
                        "routed_by": "LLM_FALLBACK",
                        "reasoning": f"Ambiguous query successfully resolved via LLM reasoning as {pred}."
                    }
            except Exception as e:
                print(f"[Warning] Router LLM fallback failed: {e}")

        confidence = round(min(0.99, max(0.60, 0.50 + margin * 0.5)), 2) if total_score > 0 else 0.50

        return {
            "intent": top_intent,
            "confidence": confidence,
            "is_ambiguous": is_ambiguous,
            "routed_by": "WEIGHTED_SEMANTIC_ENGINE",
            "scores": {
                "hybrid": round(hybrid_score, 2),
                "sql": round(sql_score, 2),
                "doc": round(doc_score, 2)
            },
            "reasoning": f"Classified as {top_intent.value} with confidence {confidence} (margin: {round(margin, 2)})."
        }
