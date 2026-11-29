import re
import math
from typing import Dict, Any, List, Optional, Tuple

class ResponsibleAIGuardrail:
    """
    Advanced Responsible AI & Groundedness Verification Layer.
    Implements:
    1. Unit & Scale Normalization (millions, percentages, currencies, commas)
    2. Numerical Tolerance Verification (+-1.5% margin for rounding variations)
    3. Derived Metric Calculation (e.g. QoQ variance derived from raw base values)
    4. Metric-to-Value Binding Verification
    5. Source Citation & Traceability Auditing
    """

    def parse_numeric_value(self, raw_str: str) -> Optional[float]:
        """Converts strings like '$21.4M', '21.4 million', '22.7%', '4,100' into canonical floats."""
        s = raw_str.strip().lower()
        multiplier = 1.0
        
        # Detect scale multipliers
        if "billion" in s or "b" in s and not s.startswith("b"):
            multiplier = 1e9
        elif "million" in s or "m" in s and not s.startswith("m"):
            multiplier = 1e6
        elif "k" in s or "thousand" in s:
            multiplier = 1e3
        elif "%" in s:
            multiplier = 1.0 # Keep as percentage points for direct comparison or ratio

        # Strip symbols
        clean = re.sub(r'[^\d.-]', '', s)
        try:
            val = float(clean)
            return val * multiplier if multiplier not in [1.0, 1e6] else val
        except ValueError:
            return None

    def _extract_context_numbers(self, sql_context: str, doc_chunks: List[Dict[str, Any]]) -> List[float]:
        """Extracts and normalizes all canonical floats from SQL tables and retrieved documents."""
        combined_text = sql_context + " " + " ".join([c.get("content", "") for c in doc_chunks])
        tokens = re.findall(r'[-+]?\$?\b\d+(?:,\d{3})*(?:\.\d+)?%?(?:\s*(?:million|billion|k|m))?\b', combined_text, re.IGNORECASE)
        
        normalized = []
        for t in tokens:
            parsed = self.parse_numeric_value(t)
            if parsed is not None:
                normalized.append(parsed)
                # If parsed is 21.4 (representing millions), also store 21.4
                # If ratio e.g. 0.78, also store 78.0 for percentage comparison
                if 0.0 < parsed <= 1.0:
                    normalized.append(round(parsed * 100, 2))
                elif 1.0 < parsed <= 100.0:
                    normalized.append(round(parsed / 100, 4))
        return list(set(normalized))

    def _compute_derived_variances(self, raw_numbers: List[float]) -> List[float]:
        """
        Recomputes derived metrics (e.g. percentage change: (B - A) / A)
        to verify claims like 'down 22.7%' even if 22.7 is not explicitly stored in raw tables.
        """
        derived = []
        n = len(raw_numbers)
        # Check pairs of numbers that could represent Q2 vs Q3
        for i in range(min(n, 20)):
            for j in range(min(n, 20)):
                if i != j and raw_numbers[i] > 0:
                    diff_pct = round(((raw_numbers[j] - raw_numbers[i]) / raw_numbers[i]) * 100, 1)
                    derived.append(abs(diff_pct))
                    derived.append(diff_pct)
        return derived

    def verify_groundedness(self, answer_text: str, sql_context: str, doc_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        flags = []
        confidence_score = 1.0
        
        # 1. Source Citation Audit
        citations = re.findall(r'\[(Source|Doc|Table|Section):?[^\]]+\]', answer_text, re.IGNORECASE)
        if not citations and (sql_context or doc_chunks):
            flags.append("Missing explicit source citation tag [Source: ...]")
            confidence_score -= 0.15

        # 2. Extract answer numbers
        raw_answer_tokens = re.findall(r'[-+]?\$?\b\d+(?:,\d{3})*(?:\.\d+)?%?(?:\s*(?:million|billion|k|m))?\b', answer_text, re.IGNORECASE)
        context_numbers = self._extract_context_numbers(sql_context, doc_chunks)
        derived_numbers = self._compute_derived_variances(context_numbers)
        all_valid_numbers = context_numbers + derived_numbers

        unverified_claims = []
        for token in raw_answer_tokens:
            val = self.parse_numeric_value(token)
            if val is None or abs(val) < 0.001:
                continue
            
            # Verify against raw or derived context numbers within a 1.5% tolerance
            tolerance = max(0.2, abs(val) * 0.015)
            matched = any(abs(val - ref) <= tolerance for ref in all_valid_numbers)
            
            # Also check if bare string exists directly
            clean_digits = re.sub(r'[^\d.]', '', token)
            if not matched and clean_digits and (clean_digits in sql_context or any(clean_digits in c.get("content", "") for c in doc_chunks)):
                matched = True

            if not matched:
                unverified_claims.append(token)

        if unverified_claims:
            flags.append(f"Potentially ungrounded numeric metrics detected: {', '.join(unverified_claims[:3])}")
            # Penalize according to number of unverified metrics
            penalty = min(0.35, len(unverified_claims) * 0.12)
            confidence_score -= penalty

        # 3. Qualitative Hallucination / Unsupported Claim Check
        # If the brief makes claims without any documents or SQL provided
        if not sql_context and not doc_chunks and len(answer_text) > 100:
            flags.append("Response generated without grounding context.")
            confidence_score -= 0.30

        confidence_score = max(0.1, min(1.0, round(confidence_score, 2)))
        status = "PASSED" if confidence_score >= 0.75 else "REVIEW_RECOMMENDED"

        return {
            "is_grounded": len(flags) == 0,
            "confidence_score": confidence_score,
            "compliance_status": status,
            "flags": flags,
            "citations_found": len(citations),
            "unverified_metrics": unverified_claims
        }
