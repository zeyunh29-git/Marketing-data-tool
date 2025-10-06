
"""
SQL_AI_Agent_v4.py — NL → T‑SQL agent with discovery-confirm flow.

Features
- Reads schema from "BISQL3 DB Object List.xlsx" (Object + Columns sheets).
- Ignores BISQL3_SF entirely (not referenced).
- Optional injection for missing tables (e.g., dbo.PensionMemberData, mkt.marketing_member_details).
- Keyword→table routing (e.g., "web login" → dbo.PensionMemberData).
- Column synonyms for: PensionMemberData, marketing_member_details.
- Candidate finder: returns top-3 tables by keyword match + their top matching columns.
- Two-step flow:
  1) discovery: list candidates + suggested columns, ask for confirmation
  2) confirmed: generate bracketed, SELECT-only SQL with date predicate logic
- Identifiers are bracket-quoted: [Schema].[Table], [Column].
- Safe: generates SELECT only.
"""

import re, json, datetime, pandas as pd, numpy as np, os, unicodedata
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

def bracket_ident(ident: str) -> str:
    if ident is None: return ""
    parts = [p.strip("[] ") for p in ident.split(".")]
    parts = [p for p in parts if p]
    return ".".join(f"[{p}]" for p in parts)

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
        t.columns[normalize(column)] = Column(name=column, data_type=str(data_type or ""))

    def get(self, fq: str) -> Optional[Table]:
        return self.tables.get(normalize(fq))

    def list_tables(self) -> List[Table]:
        return list(self.tables.values())

    def find_best_table(self, terms: Set[str]) -> Optional[Table]:
        best = None; best_score = -1.0
        for t in self.tables.values():
            score = 0.0
            # table/schema name match
            t_name = normalize(f"{t.schema}.{t.name}")
            score += sum(1 for term in terms if term in t_name)
            # column matches
            for col in t.columns.values():
                cname = normalize(col.name)
                score += 0.2 * sum(1 for term in terms if term in cname)
            if score > best_score:
                best = t; best_score = score
        return best

# -----------------------------
# Candidate finder
# -----------------------------

def _keyword_tokens(text: str) -> Set[str]:
    return set(w for w in re.findall(r"[a-z0-9_]+", normalize(text)) if len(w) > 2)

def _score_name(name: str, tokens: Set[str]) -> float:
    n = normalize(name)
    if not n or not tokens:
        return 0.0
    hits = sum(1 for t in tokens if t in n)
    words = set(re.findall(r"[a-z0-9]+", n))
    exact_hits = len(tokens & words)
    return float(hits + 0.5 * exact_hits)

def find_top_candidates(repo: SchemaRepository, user_text: str, top_k: int = 3):
    tokens = _keyword_tokens(user_text)
    scored = []
    for t in repo.list_tables():
        t_score = _score_name(f"{t.schema}.{t.name}", tokens)
        col_hits = []
        for c in t.columns.values():
            s = _score_name(c.name, tokens)
            if s > 0:
                col_hits.append((c.name, s))
                t_score += 0.2 * s
        col_hits.sort(key=lambda x: x[1], reverse=True)
        scored.append({
            "table": f"{t.schema}.{t.name}",
            "score": round(t_score, 3),
            "top_columns": [name for name, _ in col_hits[:8]],
        })
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top_k]

# -----------------------------
# Agent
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

        # Keyword routes
        self.keyword_table_routes = {
            "web login": "dbo.PensionMemberData",
            "pensionmemberdata": "dbo.PensionMemberData",
        }

        # Column synonyms (add more as needed)
        self.pension_syn = {
            "last web login time": "Last Web Login Date",
            "latest web login time": "Last Web Login Date",
            "web logins within past 12 months": "Web Logins Within Past 12 Months",
            "web login count": "Web Logins Within Past 12 Months",
            "sub fund": "Sub Fund",
            "member number": "Member Number",
            "first name": "First Name",
            "last name": "Last Name",
            "age": "Age",
        }
        self.mkt_member_syn = {
            "member number": "member_number",
            "first name": "first_name",
            "last name": "last_name",
            "age": "age",
            "email": "email",
            "exited": "exited",
            "unsub": "unsub",
            "date joined fund": "date_joined_fund",
            "exit date": "exit_date",
            "account type": "account_type",
        }

        # Preferred date columns
        self.default_date_cols = ["effective_date","event_date","created_date","date_joined_fund","exit_date","transaction_date"]

    # ---------- schema ----------

    def _load_schema(self, path: str):
        xls = pd.ExcelFile(path)
        obj_df = pd.read_excel(xls, sheet_name="Object")
        col_df = pd.read_excel(xls, sheet_name="Columns")
        for _, row in obj_df.iterrows():
            schema = str(row.get("schema_name","")).strip()
            name   = str(row.get("object_name","")).strip()
            if schema and name:
                self.repo.add_table(schema, name)
        for _, row in col_df.iterrows():
            schema = str(row.get("schema_name","")).strip()
            name   = str(row.get("object_name","")).strip()
            col    = str(row.get("column_name","")).strip()
            dtype  = str(row.get("data_type","varchar")).strip()
            if schema and name and col:
                self.repo.add_column(schema, name, col, dtype)

    # ---------- routing & matching ----------

    def _route_table(self, user_text: str) -> Optional[Table]:
        txt = normalize(user_text)
        for kw, fq in self.keyword_table_routes.items():
            if kw in txt:
                t = self.repo.get(fq)
                if t: 
                    return t
        return None

    def _choose_table(self, terms: Set[str], user_text: str) -> Table:
        t = self._route_table(user_text)
        if t: return t
        t = self.repo.find_best_table(terms)
        if t: return t
        return self.repo.list_tables()[0]

    def _best_match_column(self, table: Table, hint: str) -> Optional[str]:
        hint_n = normalize(hint)

        # Synonyms
        fq = normalize(table.fq)
        if fq == "dbo.pensionmemberdata":
            alt = self.pension_syn.get(hint_n)
            if alt: return alt
        if fq == "mkt.marketing_member_details":
            alt = self.mkt_member_syn.get(hint_n)
            if alt: return alt

        # Exact or substring match
        if hint_n in table.columns:
            return table.columns[hint_n].name
        for col in table.columns.values():
            if hint_n in normalize(col.name):
                return col.name
        return None

    def _first_existing_date_col(self, table: Table, user_text: str = "") -> Optional[str]:
        txt = normalize(user_text)
        if "web login" in txt:
            for candidate in ["Last Web Login Date","Last_Web_Login_Date","LastLoginDate"]:
                col = self._best_match_column(table, candidate)
                if col: return col
        for name in self.default_date_cols:
            col = self._best_match_column(table, name)
            if col: return col
        for col in table.columns.values():
            if any(dt in normalize(col.data_type) for dt in ["date","datetime","timestamp"]):
                return col.name
        return None

    # ---------- public: discovery ----------

    def discover(self, user_text: str, top_k: int = 3) -> Dict[str, Any]:
        cands = find_top_candidates(self.repo, user_text, top_k=top_k)
        # Heuristic proposed columns from best candidate
        proposed = []
        if cands:
            best_fq = cands[0]["table"]
            t = self.repo.get(best_fq)
            if t:
                # Try to pull obvious fields referenced in the question
                wants = ["sub fund","member number","first name","last name","age",
                         "web logins within past 12 months","last web login time"]
                seen = set()
                for w in wants:
                    c = self._best_match_column(t, w)
                    if c and c not in seen:
                        proposed.append(c); seen.add(c)
        return {
            "candidates": cands,
            "suggested_projection": proposed,
            "ask_confirmation": True,
            "message": "Select a table and columns to use, or refine your request."
        }

    # ---------- public: SQL generation ----------

    def generate_sql(self, user_text: str, forced_table: Optional[str] = None, forced_columns: Optional[List[str]] = None) -> Tuple[str, Dict[str, Any]]:
        terms = _keyword_tokens(user_text)

        table = None
        if forced_table:
            table = self.repo.get(forced_table)
        table = table or self._choose_table(terms, user_text)

        # Select list
        select_cols: List[str] = []
        if forced_columns:
            for raw in forced_columns:
                colname = self._best_match_column(table, raw) or raw
                select_cols.append(bracket_ident(colname))
        else:
            # Fallback to a few helpful columns
            wants = ["sub fund","member number","first name","last name","age"]
            for w in wants:
                c = self._best_match_column(table, w)
                if c:
                    select_cols.append(bracket_ident(c))
            # add login-specific columns when mentioned
            if "web login" in normalize(user_text):
                for w in ["web logins within past 12 months","last web login time"]:
                    c = self._best_match_column(table, w)
                    if c:
                        select_cols.append(bracket_ident(c))

            # fallback to first few columns if still empty
            if not select_cols:
                select_cols = [bracket_ident(col.name) for col in list(table.columns.values())[:6]]

        # WHERE: last 12 months if mentioned
        where_parts = []
        if "last 12 month" in normalize(user_text) or "last 12 months" in normalize(user_text):
            date_col = self._first_existing_date_col(table, user_text)
            if date_col:
                where_parts.append(f"{bracket_ident(date_col)} >= DATEADD(month, -12, CAST(GETDATE() AS date))")

        sql = f"SELECT {', '.join(select_cols)} FROM {bracket_ident(table.schema)}.{bracket_ident(table.name)}"
        if where_parts:
            sql += " WHERE " + " AND ".join(where_parts)

        # ORDER BY latest login if present
        if "web login" in normalize(user_text):
            last_login = self._best_match_column(table, "last web login time")
            if last_login:
                sql += f" ORDER BY {bracket_ident(last_login)} DESC"

        meta = {
            "chosen_table": table.fq,
            "selected": select_cols,
            "where": where_parts
        }
        return sql, meta

# -----------------------------
# Demo
# -----------------------------

def _demo():
    excel = "/mnt/data/BISQL3 DB Object List.xlsx"
    agent = SQLAIAgentV4(
        schema_excel=excel,
        inject_tables=[
            # Only used if these aren't present in the workbook; safe to keep.
            {
              "schema_name":"dbo",
              "object_name":"PensionMemberData",
              "columns":[
                {"column_name":"Sub Fund","data_type":"varchar"},
                {"column_name":"Member Number","data_type":"varchar"},
                {"column_name":"First Name","data_type":"varchar"},
                {"column_name":"Last Name","data_type":"varchar"},
                {"column_name":"Age","data_type":"int"},
                {"column_name":"Web Logins Within Past 12 Months","data_type":"int"},
                {"column_name":"Last Web Login Date","data_type":"datetime"}
              ]
            },
            {
              "schema_name":"mkt",
              "object_name":"marketing_member_details",
              "columns":[
                {"column_name":"member_number","data_type":"varchar"},
                {"column_name":"personid","data_type":"int"},
                {"column_name":"first_name","data_type":"varchar"},
                {"column_name":"last_name","data_type":"varchar"},
                {"column_name":"email","data_type":"varchar"},
                {"column_name":"age","data_type":"int"},
                {"column_name":"exited","data_type":"char"},
                {"column_name":"unsub","data_type":"char"},
                {"column_name":"date_joined_fund","data_type":"date"},
                {"column_name":"exit_date","data_type":"date"},
                {"column_name":"account_type","data_type":"varchar"}
              ]
            }
        ]
    )

    q = "Show pension members' web login count in last 12 month and when is the latest web login time with general user details like sub fund , member number , first name , last name and age . with columns quote for each column"

    print("=== DISCOVERY ===")
    disc = agent.discover(q, top_k=3)
    print(json.dumps(disc, indent=2))

    print("\n=== CONFIRMED (using top-1) ===")
    top = disc["candidates"][0]["table"] if disc["candidates"] else None
    cols = disc["suggested_projection"]
    sql, meta = agent.generate_sql(q, forced_table=top, forced_columns=cols)
    print("SQL:\n", sql)
    print("\nMETA:\n", json.dumps(meta, indent=2))

if __name__ == "__main__":
    _demo()
