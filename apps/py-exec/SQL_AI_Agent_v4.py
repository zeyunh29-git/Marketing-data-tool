"""
SQL_AI_Agent_v4.py — Enhanced NL → T‑SQL generator with discovery and confirmation pattern.

Highlights
- Loads schema from "BISQL3 DB Object List.xlsx" (sheets: Object, Columns).
- Discovery phase: finds best matching tables and suggests columns
- User confirmation: allows user to select table and columns before SQL generation
- Generates safe SELECT-only T‑SQL for SQL Server.
- Handles common patterns: filters, ranges, dates, IN lists, LIKE/contains, aggregates (count/sum/avg),
  grouping, TOP N, ORDER BY, DISTINCT, date buckets (year/month), last N days/months/years.
- Returns both the SQL text and an "explanation" JSON for traceability.

Usage
-----
from SQL_AI_Agent_v4 import SQLAIAgentV4

agent = SQLAIAgentV4(
    schema_excel="/path/to/BISQL3 DB Object List.xlsx",
    inject_tables=[...]  # optional safety net
)

# Step 1: Discovery
discovery = agent.discover("Show pension members' web login count", top_k=3)
# => {"candidates": [...], "suggested_projection": [...], "ask_confirmation": True}

# Step 2: Generate SQL after user confirmation
sql, meta = agent.generate_sql(
    "Show pension members' web login count",
    forced_table=discovery["candidates"][0]["table"],
    forced_columns=discovery["suggested_projection"]
)
"""

import re, json, math, datetime, pandas as pd, numpy as np, textwrap, os, unicodedata
from typing import Dict, List, Tuple, Any, Optional, Set
from dataclasses import dataclass, field

# -----------------------------
# Utilities
# -----------------------------

def normalize(s: str) -> str:
    if s is None:
        return ""
    s = unicodedata.normalize("NFKD", s)
    return re.sub(r"\s+", " ", s.strip().lower())

def tokenize(text: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9_]+|>=|<=|!=|==|=|<|>|,|\(|\)|\*|%", text)

def sql_quote(value: str) -> str:
    return value.replace("'", "''")

# -----------------------------
# Schema model
# -----------------------------

@dataclass
class Column:
    name: str
    data_type: str

@dataclass
class Table:
    schema: str
    name: str
    columns: Dict[str, Column] = field(default_factory=dict)

    @property
    def fq(self) -> str:
        return f"{self.schema}.{self.name}"

class SchemaRepository:
    def __init__(self):
        self.tables: Dict[str, Table] = {}

    def add_table(self, schema: str, name: str):
        key = f"{normalize(schema)}.{normalize(name)}"
        if key not in self.tables:
            self.tables[key] = Table(schema=schema, name=name)
        return self.tables[key]

    def add_column(self, schema: str, table: str, column: str, data_type: str):
        t = self.add_table(schema, table)
        t.columns[normalize(column)] = Column(name=column, data_type=data_type)

    def list_tables(self) -> List[Table]:
        return list(self.tables.values())

    def find_best_table(self, terms: Set[str]) -> Optional[Table]:
        # Simple score: number of matching columns by name substrings
        best = None
        best_score = -1
        for t in self.tables.values():
            score = 0
            for term in terms:
                for col in t.columns.values():
                    if term in normalize(col.name):
                        score += 1
            # prefer mkt.marketing_member_details if tie
            if score > best_score or (score == best_score and normalize(t.fq) == "mkt.marketing_member_details"):
                best = t
                best_score = score
        return best

    def find_candidate_tables(self, terms: Set[str], top_k: int = 3) -> List[Dict[str, Any]]:
        """Find top-k candidate tables with scores and matching columns"""
        candidates = []
        
        for t in self.tables.values():
            score = 0
            matching_columns = []
            
            for term in terms:
                for col in t.columns.values():
                    col_norm = normalize(col.name)
                    if term in col_norm:
                        score += 1
                        if col.name not in matching_columns:
                            matching_columns.append(col.name)
            
            if score > 0:
                candidates.append({
                    "table": t.fq,
                    "schema": t.schema,
                    "name": t.name,
                    "score": score,
                    "matching_columns": matching_columns,
                    "total_columns": len(t.columns)
                })
        
        # Sort by score (descending) and return top_k
        candidates.sort(key=lambda x: x["score"], reverse=True)
        return candidates[:top_k]

# -----------------------------
# NL → intent extraction (very lightweight rules)
# -----------------------------

AGG_KEYWORDS = {
    "count": "COUNT",
    "number": "COUNT",
    "how many": "COUNT",
    "sum": "SUM",
    "total": "SUM",
    "avg": "AVG",
    "average": "AVG",
    "min": "MIN",
    "max": "MAX",
    "distinct": "DISTINCT"
}

DATE_KEYWORDS = [
    "today", "yesterday", "last", "past", "days", "weeks", "months", "years",
    "this year", "this month"
]

COMPARATORS = {
    ">=": ">=",
    "<=": "<=",
    "!=": "<>",
    ">": ">",
    "<": "<",
    "=": "=",
    "==": "="
}

# Business synonyms
BUSINESS_SYNONYMS = {
    "active": {"exited": "N", "unsub": "N"},
    "not exited": {"exited": "N"},
    "exited": {"exited": "Y"},
    "unsubscribed": {"unsub": "Y"},
    "not unsubscribed": {"unsub": "N"},
    "income account": {"account_type": "Income"},
    "accumulation account": {"account_type": "Accumulation"},
    "accum": {"account_type": "Accumulation"},
    "pension": {"account_type": "Income"},
    "pension members": {"account_type": "Income"},
    "web login": {"web_login": "Y"},
    "web logins": {"web_login": "Y"},
}

AGE_BAND_PATTERN = re.compile(r"(?:^|[^0-9])(\d{1,3})\s*-\s*(\d{1,3})(?:[^0-9]|$)")

def extract_age_bands(text: str) -> List[Tuple[int,int]]:
    bands = []
    for m in AGE_BAND_PATTERN.finditer(text):
        a, b = int(m.group(1)), int(m.group(2))
        if a <= b:
            bands.append((a,b))
    if "55+" in text or re.search(r"\b55\+\b", text):
        bands.append((55, 200))
    return bands

def parse_last_n_periods(text: str) -> Optional[Tuple[int, str]]:
    m = re.search(r"last\s+(\d+)\s+(day|days|week|weeks|month|months|year|years)", text)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        return n, unit
    m = re.search(r"past\s+(\d+)\s+(day|days|week|weeks|month|months|year|years)", text)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        return n, unit
    return None

def build_date_predicate(date_col: str, text: str) -> Optional[str]:
    text_norm = normalize(text)
    rel = parse_last_n_periods(text_norm)
    if "today" in text_norm:
        return f"{date_col} >= CAST(GETDATE() AS date)"
    if "yesterday" in text_norm:
        return f"{date_col} >= CAST(DATEADD(day,-1,GETDATE()) AS date) AND {date_col} < CAST(GETDATE() AS date)"
    if "this month" in text_norm:
        return f"{date_col} >= DATEFROMPARTS(YEAR(GETDATE()), MONTH(GETDATE()), 1)"
    if "this year" in text_norm:
        return f"{date_col} >= DATEFROMPARTS(YEAR(GETDATE()), 1, 1)"
    if rel:
        n, unit = rel
        unit_map = {
            "day":"day", "days":"day",
            "week":"week", "weeks":"week",
            "month":"month", "months":"month",
            "year":"year", "years":"year"
        }
        tsql_unit = unit_map[unit]
        return f"{date_col} >= DATEADD({tsql_unit}, -{n}, CAST(GETDATE() AS date))"
    # 'in 2024' / 'in 2025-06'
    m = re.search(r"in\s+(\d{4})(?:-(\d{2}))?", text_norm)
    if m:
        y = int(m.group(1)); mm = m.group(2)
        if mm:
            return f"{date_col} >= DATEFROMPARTS({y},{int(mm)},1) AND {date_col} < DATEADD(month,1,DATEFROMPARTS({y},{int(mm)},1))"
        else:
            return f"{date_col} >= DATEFROMPARTS({y},1,1) AND {date_col} < DATEFROMPARTS({y+1},1,1)"
    return None

def suggest_columns_for_query(user_text: str, table: Table) -> List[str]:
    """Suggest relevant columns based on user query and table schema"""
    text_norm = normalize(user_text)
    suggested = []
    
    # Always include basic identifiers first
    id_cols = [col.name for col in table.columns.values() 
               if any(term in normalize(col.name) for term in ['id', 'number', 'key', 'code'])]
    suggested.extend(id_cols[:2])
    
    # Name columns
    name_cols = [col.name for col in table.columns.values() 
                 if any(name in normalize(col.name) for name in ['name', 'first', 'last', 'given', 'surname', 'full'])]
    suggested.extend(name_cols[:2])
    
    # Query-specific column selection
    if any(term in text_norm for term in ['web', 'login', 'online', 'digital']):
        web_cols = [col.name for col in table.columns.values() 
                    if any(term in normalize(col.name) for term in ['web', 'login', 'online', 'digital', 'internet'])]
        suggested.extend(web_cols)
    
    if any(term in text_norm for term in ['email', 'contact', 'communication']):
        email_cols = [col.name for col in table.columns.values() 
                      if any(term in normalize(col.name) for term in ['email', 'mail', 'contact'])]
        suggested.extend(email_cols)
    
    if any(term in text_norm for term in ['phone', 'mobile', 'telephone', 'call']):
        phone_cols = [col.name for col in table.columns.values() 
                      if any(term in normalize(col.name) for term in ['phone', 'mobile', 'telephone', 'call', 'tel'])]
        suggested.extend(phone_cols)
    
    if any(term in text_norm for term in ['address', 'location', 'postal', 'street']):
        address_cols = [col.name for col in table.columns.values() 
                        if any(term in normalize(col.name) for term in ['address', 'location', 'postal', 'street', 'suburb', 'city', 'state', 'postcode'])]
        suggested.extend(address_cols)
    
    if any(term in text_norm for term in ['demographic', 'age', 'gender', 'birth', 'dob']):
        demo_cols = [col.name for col in table.columns.values() 
                     if any(term in normalize(col.name) for term in ['age', 'gender', 'birth', 'dob', 'demographic', 'sex'])]
        suggested.extend(demo_cols)
    
    if any(term in text_norm for term in ['balance', 'amount', 'money', 'financial', 'value']):
        financial_cols = [col.name for col in table.columns.values() 
                          if any(term in normalize(col.name) for term in ['balance', 'amount', 'money', 'financial', 'value', 'total', 'sum'])]
        suggested.extend(financial_cols)
    
    if any(term in text_norm for term in ['date', 'time', 'created', 'modified', 'last', 'recent']):
        date_cols = [col.name for col in table.columns.values() 
                     if any(term in normalize(col.name) for term in ['date', 'time', 'created', 'modified', 'last', 'recent', 'updated'])]
        suggested.extend(date_cols)
    
    if any(term in text_norm for term in ['fund', 'investment', 'product']):
        fund_cols = [col.name for col in table.columns.values() 
                     if any(term in normalize(col.name) for term in ['fund', 'investment', 'product', 'portfolio', 'asset'])]
        suggested.extend(fund_cols)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_cols = []
    for col in suggested:
        if col not in seen:
            seen.add(col)
            unique_cols.append(col)
    
    return unique_cols[:10]  # Limit to 10 columns max

# -----------------------------
# Core agent
# -----------------------------

class SQLAIAgentV4:
    def __init__(self, schema_excel: str, inject_tables: Optional[List[Dict[str, Any]]] = None):
        self.repo = SchemaRepository()
        self._load_schema(schema_excel)
        if inject_tables:
            for t in inject_tables:
                sch = t["schema_name"]; name = t["object_name"]
                self.repo.add_table(sch, name)
                for col in t.get("columns", []):
                    self.repo.add_column(sch, name, col["column_name"], col.get("data_type","varchar"))
        # heuristics: preferred date columns in priority order
        self.default_date_cols = ["effective_date", "event_date", "created_date", "date_joined_fund", "exit_date", "transaction_date"]
        self.preferred_main_tables = ["mkt.marketing_member_details"]

    def _load_schema(self, path: str):
        xls = pd.ExcelFile(path)
        obj_df = pd.read_excel(xls, sheet_name="Object")
        col_df = pd.read_excel(xls, sheet_name="Columns")
        # Build tables
        for _, row in obj_df.iterrows():
            schema = str(row["schema_name"]).strip()
            name   = str(row["object_name"]).strip()
            if not schema or not name:
                continue
            self.repo.add_table(schema, name)
        # Build columns
        for _, row in col_df.iterrows():
            schema = str(row["schema_name"]).strip()
            name   = str(row["object_name"]).strip()
            col    = str(row["column_name"]).strip()
            dtype  = str(row["data_type"]).strip()
            if not schema or not name or not col:
                continue
            self.repo.add_column(schema, name, col, dtype)

    def discover(self, user_text: str, top_k: int = 3) -> Dict[str, Any]:
        """
        Discovery phase: find best matching tables and suggest columns
        
        Args:
            user_text: Natural language query
            top_k: Number of candidate tables to return
            
        Returns:
            Dictionary with candidates, suggested projection, and confirmation flag
        """
        text_norm = normalize(user_text)
        terms = set([w for w in re.findall(r"[a-z0-9_]+", text_norm) if len(w) > 2])
        
        # Find candidate tables
        candidates = self.repo.find_candidate_tables(terms, top_k)
        
        if not candidates:
            return {
                "candidates": [],
                "suggested_projection": [],
                "ask_confirmation": False,
                "message": "No matching tables found. Please refine your query."
            }
        
        # Get the best table for column suggestions
        best_table_key = f"{normalize(candidates[0]['schema'])}.{normalize(candidates[0]['name'])}"
        best_table = self.repo.tables.get(best_table_key)
        
        suggested_projection = []
        if best_table:
            suggested_projection = suggest_columns_for_query(user_text, best_table)
        
        return {
            "candidates": candidates,
            "suggested_projection": suggested_projection,
            "ask_confirmation": True,
            "message": f"Found {len(candidates)} candidate table(s). Please select a table and review the suggested columns."
        }

    def generate_sql(self, user_text: str, forced_table: Optional[str] = None, forced_columns: Optional[List[str]] = None) -> Tuple[str, Dict[str, Any]]:
        """
        Generate SQL query with optional table and column constraints
        
        Args:
            user_text: Natural language query
            forced_table: Specific table to use (e.g., "dbo.PensionMemberData")
            forced_columns: Specific columns to include
            
        Returns:
            Tuple of (SQL query, metadata)
        """
        text_norm = normalize(user_text)
        terms = set([w for w in re.findall(r"[a-z0-9_]+", text_norm) if len(w) > 2])
        
        # Choose table
        if forced_table:
            # Find the table by forced_table name
            table = None
            for t in self.repo.tables.values():
                if t.fq == forced_table or normalize(t.fq) == normalize(forced_table):
                    table = t
                    break
            if not table:
                raise ValueError(f"Table '{forced_table}' not found in schema")
        else:
            table = self._choose_table(terms)

        select_cols: List[str] = []
        where_predicates: List[str] = []
        group_by_cols: List[str] = []
        order_by: Optional[str]   = None
        top_n: Optional[int]      = None
        distinct: bool            = False
        aggregates: List[Tuple[str,str]] = []  # (func, col)

        # Use forced columns if provided
        if forced_columns:
            select_cols = forced_columns[:]
        else:
            # Pick columns that are mentioned explicitly
            mentioned_cols = self._infer_columns(table, terms)
            select_cols = mentioned_cols[:5] if mentioned_cols else list(col.name for col in list(table.columns.values())[:5])

        # Distinct
        if "distinct" in text_norm:
            distinct = True

        # Top N
        m = re.search(r"\btop\s+(\d+)\b", text_norm)
        if m:
            top_n = int(m.group(1))

        # Aggregation intents
        agg_func = None
        for k, func in AGG_KEYWORDS.items():
            if k in text_norm:
                agg_func = func
                break

        # Add business synonyms as predicates
        for phrase, mapping in BUSINESS_SYNONYMS.items():
            if phrase in text_norm:
                for col, val in mapping.items():
                    colname = self._best_match_column(table, col) or col
                    if isinstance(val, (int,float)):
                        where_predicates.append(f"{colname} = {val}")
                    else:
                        where_predicates.append(f"{colname} = '{sql_quote(val)}'")

        # Age bands
        age_bands = extract_age_bands(user_text)
        age_col = self._best_match_column(table, "age") or "age"
        if age_bands:
            case_parts = []
            for lo, hi in age_bands:
                case_parts.append(f"WHEN {age_col} BETWEEN {lo} AND {hi} THEN '{lo}-{hi}'")
            select_cols.append(f"CASE {' '.join(case_parts)} ELSE 'other' END AS age_band")
            group_by_cols.append("age_band")

        # Date filter
        date_col = self._first_existing_date_col(table)
        date_pred = build_date_predicate(date_col, user_text) if date_col else None
        if date_pred:
            where_predicates.append(date_pred)

        # Free-form comparators: e.g., "age >= 55", "balance > 1000"
        for comp_symbol in sorted(COMPARATORS.keys(), key=len, reverse=True):
            for m in re.finditer(rf"\b([a-z_][a-z0-9_ ]*)\s*{re.escape(comp_symbol)}\s*([0-9][0-9\.\-]*)", text_norm):
                raw_col, raw_val = m.group(1).strip(), m.group(2).strip()
                colname = self._best_match_column(table, raw_col)
                if colname:
                    where_predicates.append(f"{colname} {COMPARATORS[comp_symbol]} {raw_val}")

        # Contains / like
        for m in re.finditer(r"(?:where|with|having|)\s*([a-z_][a-z0-9_ ]*)\s+contains\s+'([^']+)'", text_norm):
            raw_col, raw_val = m.group(1).strip(), m.group(2).strip()
            colname = self._best_match_column(table, raw_col)
            if colname:
                where_predicates.append(f"{colname} LIKE '%{sql_quote(raw_val)}%'")

        # IN list: "status in (A,B,C)"
        m = re.search(r"([a-z_][a-z0-9_ ]*)\s+in\s*\(([^)]+)\)", text_norm)
        if m:
            raw_col = m.group(1).strip()
            items = [it.strip().strip("'\"") for it in m.group(2).split(",")]
            colname = self._best_match_column(table, raw_col)
            if colname and items:
                items_sql = ", ".join(f"'{sql_quote(it)}'" for it in items)
                where_predicates.append(f"{colname} IN ({items_sql})")

        # Group by mentions
        if "by " in text_norm:
            after_by = text_norm.split("by ", 1)[1]
            # crude split
            by_parts = re.split(r",| and ", after_by)
            by_cols = []
            for part in by_parts:
                tok = re.findall(r"[a-z_][a-z0-9_ ]*", part)
                if not tok: continue
                candidate = tok[0].strip()
                col = self._best_match_column(table, candidate)
                if col:
                    by_cols.append(col)
            for c in by_cols:
                if c not in group_by_cols:
                    group_by_cols.append(c)

        # Decide SELECT list and agg
        if agg_func:
            if group_by_cols:
                # count rows per group
                aggregates.append((agg_func, "*"))
            else:
                aggregates.append((agg_func, "*"))
        else:
            # Default columns: show the mentioned ones or first few columns
            if not forced_columns:
                if mentioned_cols:
                    select_cols.extend(mentioned_cols[:5])
                else:
                    select_cols.extend(list(col.name for col in list(table.columns.values())[:5]))

        # Build SELECT
        select_clause = "SELECT "
        if top_n:
            select_clause += f"TOP ({top_n}) "
        if distinct and not aggregates:
            select_clause += "DISTINCT "

        select_parts = []
        for func, col in aggregates:
            if func == "COUNT" and col == "*":
                select_parts.append("COUNT(*) AS cnt")
            elif func in ("SUM","AVG","MIN","MAX"):
                # try to pick a numeric column
                if col == "*" and select_cols:
                    select_parts.append(f"{func}({select_cols[0]}) AS {func.lower()}_{select_cols[0]}")
                else:
                    select_parts.append(f"{func}({col}) AS {func.lower()}_{col}")
            elif func == "DISTINCT":
                # handled via flag earlier
                pass

        if not select_parts:
            select_parts.extend(select_cols)

        if group_by_cols and not aggregates:
            # If grouping but no aggregate, add COUNT(*)
            select_parts.append("COUNT(*) AS cnt")

        if group_by_cols:
            # ensure group-by columns appear in select
            for g in group_by_cols:
                if g not in select_parts and not any(g in p for p in select_parts):
                    select_parts.insert(0, g)

        select_clause += ", ".join(select_parts)

        from_clause = f"FROM {table.fq}"

        where_clause = ""
        if where_predicates:
            where_clause = "WHERE " + " AND ".join(where_predicates)

        group_by_clause = ""
        if group_by_cols:
            # only raw column names (not aliased expressions) for GROUP BY
            gb = [g for g in group_by_cols if re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", g)]
            if gb:
                group_by_clause = "GROUP BY " + ", ".join(gb)

        order_clause = ""
        if "desc" in text_norm and group_by_cols:
            order_clause = "ORDER BY COUNT(*) DESC"
        elif "asc" in text_norm and group_by_cols:
            order_clause = "ORDER BY COUNT(*) ASC"

        sql = " ".join([select_clause, from_clause, where_clause, group_by_clause, order_clause]).strip()

        meta = {
            "chosen_table": table.fq,
            "mentioned_columns": select_cols,
            "age_bands": age_bands,
            "date_col": date_col,
            "date_predicate": date_pred,
            "group_by": group_by_cols,
            "aggregates": aggregates,
            "distinct": distinct,
            "top_n": top_n,
            "forced_table": forced_table,
            "forced_columns": forced_columns
        }
        return sql, meta

    # ------------- helpers -------------

    def _choose_table(self, terms: Set[str]) -> Table:
        # prioritize preferred main tables if they exist
        for fq in self.preferred_main_tables:
            key = normalize(fq)
            if key in self.repo.tables:
                return self.repo.tables[key]
        # else pick best match by column coverage
        t = self.repo.find_best_table(terms)
        if t is None:
            # fallback: first table
            t = self.repo.list_tables()[0]
        return t

    def _infer_columns(self, table: Table, terms: Set[str]) -> List[str]:
        hits = []
        for term in terms:
            for col in table.columns.values():
                if term in normalize(col.name):
                    hits.append(col.name)
        # stable unique
        seen = set()
        ordered = []
        for h in hits:
            if h not in seen:
                ordered.append(h)
                seen.add(h)
        return ordered

    def _best_match_column(self, table: Table, hint: str) -> Optional[str]:
        hint_n = normalize(hint)
        # exact
        if hint_n in table.columns:
            return table.columns[hint_n].name
        # substring
        for col in table.columns.values():
            if hint_n in normalize(col.name):
                return col.name
        return None

    def _first_existing_date_col(self, table: Table) -> Optional[str]:
        # look for preferred date cols first
        for name in self.default_date_cols:
            col = self._best_match_column(table, name)
            if col:
                return col
        # else any date/datetime column
        for col in table.columns.values():
            if any(dt in normalize(col.data_type) for dt in ["date", "datetime", "timestamp"]):
                return col.name
        return None

# -----------------------------
# Simple CLI/testing
# -----------------------------

def _demo():
    excel = "/mnt/data/BISQL3 DB Object List.xlsx"
    agent = SQLAIAgentV4(schema_excel=excel,
                       inject_tables=[
                           {
                               "schema_name": "mkt",
                               "object_name": "marketing_member_details",
                               "columns": [
                                   {"column_name":"member_number","data_type":"varchar"},
                                   {"column_name":"personid","data_type":"int"},
                                   {"column_name":"email","data_type":"varchar"},
                                   {"column_name":"salutation","data_type":"varchar"},
                                   {"column_name":"exited","data_type":"char"},
                                   {"column_name":"unsub","data_type":"char"},
                                   {"column_name":"date_joined_fund","data_type":"date"},
                                   {"column_name":"exit_date","data_type":"date"},
                                   {"column_name":"age","data_type":"int"},
                                   {"column_name":"account_type","data_type":"varchar"}
                               ]
                           }
                       ])
    
    # Step 1: Discovery
    user_text = "Show pension members' web login count in last 12 months"
    discovery = agent.discover(user_text, top_k=3)
    print("Discovery:", json.dumps(discovery, indent=2))
    
    # Step 2: Generate SQL after user confirmation
    if discovery["candidates"]:
        choice_table = discovery["candidates"][0]["table"]
        choice_cols = discovery["suggested_projection"]
        sql, meta = agent.generate_sql(user_text, forced_table=choice_table, forced_columns=choice_cols)
        print("\nGenerated SQL:", sql)
        print("Metadata:", json.dumps(meta, indent=2))

if __name__ == "__main__":
    _demo()
