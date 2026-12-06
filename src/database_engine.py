import duckdb
import pandas as pd
import re
from typing import Dict, Any, Tuple, Set
from src.config import DB_PATH, GEMINI_API_KEY, OPENAI_API_KEY, GEMINI_MODEL, get_gemini_client

class DatabaseAnalyticsEngine:
    def __init__(self, db_path: str = str(DB_PATH)):
        self.db_path = db_path
        self._ensure_db()
        self.valid_tables, self.valid_columns = self._introspect_schema()
        self._schema_summary = None

    def _ensure_db(self):
        con = duckdb.connect(self.db_path)
        tables = con.execute("SHOW TABLES;").fetchall()
        con.close()
        if not tables:
            from data.database.seed_data import seed_database
            seed_database()

    def _introspect_schema(self) -> Tuple[Set[str], Set[str]]:
        """Introspects existing table names and column names for strict schema validation."""
        con = duckdb.connect(self.db_path, read_only=True)
        tables = {t[0].lower() for t in con.execute("SHOW TABLES;").fetchall()}
        columns = set()
        for t in tables:
            cols = con.execute(f"DESCRIBE {t};").fetchall()
            for col in cols:
                columns.add(col[0].lower())
        con.close()
        return tables, columns

    def get_schema_summary(self) -> str:
        """Returns cached database schema representation for LLM context."""
        if self._schema_summary is not None:
            return self._schema_summary
        con = duckdb.connect(self.db_path, read_only=True)
        tables = [t[0] for t in con.execute("SHOW TABLES;").fetchall()]
        schema_text = []
        for table in tables:
            cols = con.execute(f"DESCRIBE {table};").fetchall()
            col_desc = ", ".join([f"{col[0]} ({col[1]})" for col in cols])
            schema_text.append(f"Table: {table}\nColumns: {col_desc}")
            sample = con.execute(f"SELECT * FROM {table} LIMIT 2;").fetchdf()
            schema_text.append(f"Sample data:\n{sample.to_string(index=False)}\n")
        con.close()
        self._schema_summary = "\n".join(schema_text)
        return self._schema_summary

    def validate_sql_safety_and_schema(self, sql: str, check_explain: bool = True) -> str:
        """
        Enforces strict Enterprise SQL Guardrails:
        1. Read-Only Verification: Allows ONLY a single 'SELECT' or 'WITH' statement.
        2. Blocks mutating/IO operations (DROP, DELETE, UPDATE, ALTER, INSERT, TRUNCATE, ATTACH, COPY, EXPORT, IMPORT, CREATE, PRAGMA).
        3. Schema & Column Validation: Checks referenced tables against cached catalog and validates column/syntax binding via DuckDB EXPLAIN.
        """
        clean = re.sub(r'^```(?:sql)?\s*|\s*```$', '', sql.strip(), flags=re.IGNORECASE).strip().rstrip(";")

        # Reject multi-statement queries (ignoring semicolons inside single quotes)
        no_strings = re.sub(r"'[^']*'", "''", clean)
        if ";" in no_strings:
            raise ValueError("Security Policy Violation: Multi-statement SQL queries are not permitted.")

        # Enforce SELECT / WITH statement only
        first_token = clean.split()[0].upper() if clean.split() else ""
        if first_token not in ["SELECT", "WITH"]:
            raise ValueError(f"Security Policy Violation: Only read-only SELECT queries are permitted. Detected: '{first_token}'")

        # Prohibited keywords
        disallowed = ["DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "TRUNCATE", "ATTACH", "COPY", "EXPORT", "IMPORT", "CREATE", "PRAGMA", "CALL"]
        for keyword in disallowed:
            if re.search(rf"\b{keyword}\b", no_strings, re.IGNORECASE):
                raise ValueError(f"Security Alert: Prohibited operation '{keyword}' detected.")

        # Validate table names against catalog (excluding CTE names declared in WITH)
        cte_names = {m.lower() for m in re.findall(r'(?:\bWITH|,)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s+AS\s*\(', no_strings, re.IGNORECASE)}
        referenced_tables = {m.lower() for m in re.findall(r'\b(?:FROM|JOIN)\s+([a-zA-Z_][a-zA-Z0-9_]*)', no_strings, re.IGNORECASE)}
        unknown_tables = referenced_tables - self.valid_tables - cte_names
        if unknown_tables:
            raise ValueError(f"Schema Validation Error: Unknown table(s) referenced: {', '.join(sorted(unknown_tables))}")

        # Validate column binding and syntax against DuckDB planner without scanning rows
        if check_explain:
            con = duckdb.connect(self.db_path, read_only=True)
            try:
                con.execute(f"EXPLAIN {clean}")
            except Exception as e:
                raise ValueError(f"Schema/Syntax Binding Error: {e}")
            finally:
                con.close()

        return clean

    def execute_query(self, sql: str) -> Tuple[pd.DataFrame, str]:
        """Executes a validated read-only SQL query against DuckDB."""
        validated_sql = self.validate_sql_safety_and_schema(sql, check_explain=False)
        con = duckdb.connect(self.db_path, read_only=True)
        try:
            df = con.execute(validated_sql).fetchdf()
            return df, validated_sql
        except Exception as e:
            raise RuntimeError(f"DuckDB Execution Error: {str(e)}\nAttempted query:\n{validated_sql}")
        finally:
            con.close()

    def text_to_sql(self, user_question: str) -> str:
        """Translates user natural language into schema-validated SQL."""
        self.last_sql_source = "FALLBACK_SQL"
        if GEMINI_API_KEY:
            try:
                client = get_gemini_client()
                prompt = f"""You are a senior decision analytics SQL expert for DuckDB.
Database Schema:
{self.get_schema_summary()}

Rules:
- Generate ONLY a single SELECT query.
- No markdown wrappers, no commentary.
- Use ONLY exact table and column names from the schema above.

User Question: "{user_question}"
"""
                response = client.models.generate_content(
                    model=GEMINI_MODEL,
                    contents=prompt
                )
                generated_sql = response.text.strip()
                validated = self.validate_sql_safety_and_schema(generated_sql, check_explain=True)
                self.last_sql_source = "LLM_SQL"
                return validated
            except Exception as e:
                print(f"[Warning] LLM SQL generation/validation failed: {e}. Using fallback SQL.")

        # Robust analytical mapping fallback
        q = user_question.lower()
        if "europe" in q and ("drop" in q or "q3" in q or "variance" in q or "revenue" in q or "sales" in q):
            return """
            SELECT quarter, year, region, product_line, 
                   revenue_millions, target_millions, 
                   (revenue_millions - target_millions) as variance_millions,
                   customer_retention_rate
            FROM quarterly_sales 
            WHERE region = 'Europe' 
            ORDER BY year, quarter, product_line;
            """.strip()

        elif "competitor" in q or "market share" in q or "price" in q or "biopharma" in q or "vanguard" in q:
            return """
            SELECT year, quarter, region, company, 
                   market_share_percent, avg_treatment_price_usd 
            FROM market_share_benchmarks 
            WHERE region = 'Europe' 
            ORDER BY quarter DESC, market_share_percent DESC;
            """.strip()

        elif "north america" in q:
            return """
            SELECT quarter, year, region, product_line, revenue_millions, target_millions
            FROM quarterly_sales 
            WHERE region = 'North America'
            ORDER BY year, quarter;
            """.strip()

        elif "apac" in q:
            return """
            SELECT quarter, year, region, product_line, revenue_millions, target_millions, customer_retention_rate
            FROM quarterly_sales 
            WHERE region = 'APAC'
            ORDER BY year, quarter;
            """.strip()

        else:
            return """
            SELECT region, quarter, SUM(revenue_millions) as total_revenue, 
                   SUM(target_millions) as total_target,
                   AVG(customer_retention_rate) as avg_retention
            FROM quarterly_sales 
            GROUP BY region, quarter 
            ORDER BY region, quarter;
            """.strip()

    def run_analytics_pipeline(self, user_question: str) -> Dict[str, Any]:
        """End-to-end pipeline: NL -> SQL -> Validation -> Execution -> Metrics."""
        sql = self.text_to_sql(user_question)
        df, executed_sql = self.execute_query(sql)
        
        summary = {}
        if "revenue_millions" in df.columns:
            summary["total_revenue"] = round(df["revenue_millions"].sum(), 2)
            summary["record_count"] = len(df)
            if "target_millions" in df.columns:
                summary["total_target"] = round(df["target_millions"].sum(), 2)
                summary["variance"] = round(summary["total_revenue"] - summary["total_target"], 2)

        return {
            "sql": executed_sql,
            "sql_source": getattr(self, "last_sql_source", "FALLBACK_SQL"),
            "data": df,
            "metrics": summary,
            "markdown_table": df.to_markdown(index=False)
        }
