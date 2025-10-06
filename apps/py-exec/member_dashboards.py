
"""
Member Dashboard Generator
--------------------------
- Loads a member list Excel/CSV file
- Lets you select charts to render
- Uses matplotlib (no seaborn), one chart per figure

Usage:
  python member_dashboards.py --file path/to/Active_member_list.xlsx

Notes:
  * For XLSX, install: pip install pandas openpyxl matplotlib
  * For CSV, the script will auto-detect by extension.
"""
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from datetime import datetime

def infer_columns(df):
    cols = [str(c).strip() for c in df.columns]
    lower_cols = {c.lower(): c for c in cols}
    def find_col(candidates):
        for key in candidates:
            if key in lower_cols:
                return lower_cols[key]
        return None

    col_defs = {'member_id': ['memberid', 'member_id', 'id', 'member no', 'member_no', 'member number', 'membernumber'], 'first_name': ['first name', 'firstname', 'givenname', 'given name'], 'last_name': ['last name', 'lastname', 'surname', 'family name'], 'email': ['email', 'email address', 'email_address'], 'dob': ['dob', 'dateofbirth', 'date of birth', 'birthdate', 'birth date'], 'gender': ['gender', 'sex'], 'state': ['state', 'state code', 'state_code', 'region', 'location'], 'postcode': ['postcode', 'zip', 'postal code', 'postal_code'], 'join_date': ['join date', 'joindate', 'start date', 'startdate', 'membership start', 'commencement date'], 'exit_date': ['exit date', 'exitdate', 'cessation date', 'termination date', 'left date'], 'balance': ['balance', 'account balance', 'super balance', 'current balance', 'total balance'], 'salary': ['salary', 'annual salary', 'income'], 'contribution': ['contribution', 'total contribution', 'conts', 'contributions'], 'segment': ['segment', 'member segment', 'tier', 'plan'], 'status': ['status', 'member status', 'active_flag', 'active status', 'membership status'], 'age': ['age'], 'tenure_days': ['tenure days', 'tenure_days'], 'tenure_years': ['tenure years', 'tenure_years'], 'phone': ['phone', 'mobile', 'mobile phone', 'phone number'], 'employer': ['employer', 'employer name', 'company', 'employer_id', 'employer id'], 'city': ['city', 'suburb', 'town']}
    canonical_map = {}
    for canon, candidates in col_defs.items():
        canonical_map[canon] = find_col(candidates)

    # Derivations
    today = pd.Timestamp.today().normalize()
    if canonical_map.get("dob") and "age" not in [c.lower() for c in cols]:
        dob_col = canonical_map["dob"]
        try:
            dob_series = pd.to_datetime(df[dob_col], errors="coerce")
            df["__age"] = ((today - dob_series).dt.days / 365.25).astype(float)
        except Exception:
            df["__age"] = np.nan
    else:
        age_col = canonical_map.get("age")
        if age_col:
            df["__age"] = pd.to_numeric(df[age_col], errors="coerce")
        else:
            df["__age"] = np.nan

    if canonical_map.get("join_date"):
        join_dt = pd.to_datetime(df[canonical_map["join_date"]], errors="coerce")
        df["__join_month"] = join_dt.dt.to_period("M").astype(str)
        df["__tenure_years"] = ((pd.Timestamp.today().normalize() - join_dt).dt.days / 365.25)
    else:
        if canonical_map.get("tenure_years"):
            df["__tenure_years"] = pd.to_numeric(df[canonical_map["tenure_years"]], errors="coerce")
        elif canonical_map.get("tenure_days"):
            df["__tenure_years"] = pd.to_numeric(df[canonical_map["tenure_days"]], errors="coerce")/365.25
        else:
            df["__tenure_years"] = np.nan
        df["__join_month"] = np.nan

    return canonical_map, df

def chart_age_hist(df):
    s = pd.to_numeric(df["__age"], errors="coerce").dropna()
    plt.figure()
    plt.hist(s, bins=20)
    plt.title("Age distribution")
    plt.xlabel("Age")
    plt.ylabel("Members")
    plt.tight_layout()

def chart_gender_bar(df, gender_col):
    s = df[gender_col].astype(str).str.strip().replace({"": np.nan}).dropna()
    vc = s.value_counts()
    plt.figure()
    vc.plot(kind="bar")
    plt.title("Gender composition")
    plt.xlabel("Gender")
    plt.ylabel("Members")
    plt.tight_layout()

def chart_state_bar(df, state_col):
    s = df[state_col].astype(str).str.strip().replace({"": np.nan}).dropna()
    vc = s.value_counts().head(20)
    plt.figure()
    vc.plot(kind="bar")
    plt.title("Members by State/Region (Top 20)")
    plt.xlabel("State/Region")
    plt.ylabel("Members")
    plt.tight_layout()

def chart_tenure_hist(df):
    s = pd.to_numeric(df["__tenure_years"], errors="coerce").dropna()
    plt.figure()
    plt.hist(s, bins=20)
    plt.title("Tenure (years)")
    plt.xlabel("Years")
    plt.ylabel("Members")
    plt.tight_layout()

def chart_join_trend(df):
    s = df["__join_month"].dropna()
    ts = s.value_counts().rename_axis("month").reset_index(name="count")
    ts["month"] = pd.to_datetime(ts["month"], errors="coerce")
    ts = ts.dropna().sort_values("month")
    plt.figure()
    plt.plot(ts["month"], ts["count"])
    plt.title("Monthly new joins")
    plt.xlabel("Month")
    plt.ylabel("New members")
    plt.tight_layout()

def chart_balance_hist(df, balance_col):
    s = pd.to_numeric(df[balance_col], errors="coerce").dropna()
    plt.figure()
    plt.hist(s, bins=30)
    plt.title("Account balance distribution")
    plt.xlabel("Balance")
    plt.ylabel("Members")
    plt.tight_layout()

def chart_balance_by_age_band(df, balance_col):
    ages = pd.to_numeric(df["__age"], errors="coerce")
    bal = pd.to_numeric(df[balance_col], errors="coerce")
    age_band = pd.cut(ages, bins=[0,20,30,40,50,60,70,80,120], right=False,
                      labels=["0-19","20-29","30-39","40-49","50-59","60-69","70-79","80+"])
    med = pd.DataFrame({"age_band": age_band, "balance": bal}).dropna().groupby("age_band")["balance"].median()
    plt.figure()
    med.plot(kind="bar")
    plt.title("Median balance by age band")
    plt.xlabel("Age band")
    plt.ylabel("Median balance")
    plt.tight_layout()

def chart_status_bar(df, status_col):
    s = df[status_col].astype(str).str.strip().replace({"": np.nan}).dropna()
    vc = s.value_counts()
    plt.figure()
    vc.plot(kind="bar")
    plt.title("Member status")
    plt.xlabel("Status")
    plt.ylabel("Members")
    plt.tight_layout()

def chart_contrib_by_age_band(df, contrib_col):
    ages = pd.to_numeric(df["__age"], errors="coerce")
    cont = pd.to_numeric(df[contrib_col], errors="coerce")
    age_band = pd.cut(ages, bins=[0,20,30,40,50,60,70,80,120], right=False,
                      labels=["0-19","20-29","30-39","40-49","50-59","60-69","70-79","80+"])
    avg = pd.DataFrame({"age_band": age_band, "contrib": cont}).dropna().groupby("age_band")["contrib"].mean()
    plt.figure()
    avg.plot(kind="bar")
    plt.title("Average contribution by age band")
    plt.xlabel("Age band")
    plt.ylabel("Avg contribution")
    plt.tight_layout()

def chart_top_employers(df, employer_col):
    s = df[employer_col].astype(str).str.strip().replace({"": np.nan}).dropna()
    vc = s.value_counts().head(10)
    plt.figure()
    vc.plot(kind="bar")
    plt.title("Top 10 employers by member count")
    plt.xlabel("Employer")
    plt.ylabel("Members")
    plt.tight_layout()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True, help="Path to XLSX or CSV file")
    args = parser.parse_args()

    path = Path(args.file)
    if not path.exists():
        raise SystemExit(f"File not found: {path}")

    if path.suffix.lower() == ".xlsx":
        df = pd.read_excel(path)
    else:
        df = pd.read_csv(path)

    df.columns = [str(c).strip() for c in df.columns]
    canonical_map, df = infer_columns(df)

    available = [k for k,v in canonical_map.items() if v is not None]
    ideas = []

    def add_idea(key, title, requires, fn, note=""):
        if all((r.startswith("__") and r in df.columns) or canonical_map.get(r) is not None for r in requires):
            ideas.append((key, title, requires, fn, note))

    add_idea("1","Age distribution (histogram)", ["__age"], lambda: chart_age_hist(df))
    add_idea("2","Gender composition (bar)", ["gender"], lambda: chart_gender_bar(df, canonical_map["gender"]))
    add_idea("3","Members by State/Region (bar)", ["state"], lambda: chart_state_bar(df, canonical_map["state"]))
    add_idea("4","Tenure in years (histogram)", ["__tenure_years"], lambda: chart_tenure_hist(df))
    add_idea("5","Monthly new joins (line)", ["join_date","__join_month"], lambda: chart_join_trend(df))
    if canonical_map.get("balance"):
        add_idea("6","Account balance distribution (histogram)", ["balance"], lambda: chart_balance_hist(df, canonical_map["balance"]))
        add_idea("7","Median balance by age band (bar)", ["balance","__age"], lambda: chart_balance_by_age_band(df, canonical_map["balance"]))
    add_idea("8","Member status (bar)", ["status"], lambda: chart_status_bar(df, canonical_map["status"]) )
    if canonical_map.get("contribution"):
        add_idea("9","Average contribution by age band (bar)", ["contribution","__age"], lambda: chart_contrib_by_age_band(df, canonical_map["contribution"]))
    if canonical_map.get("employer"):
        add_idea("10","Top 10 employers by member count (bar)", ["employer"], lambda: chart_top_employers(df, canonical_map["employer"]))

    print("Available charts:")
    for key, title, requires, _, note in ideas:
        print(f"  {key}) {title}  | requires: {', '.join(requires)} {'| '+note if note else ''}")

    choices = input("Enter chart numbers separated by commas (e.g., 1,3,5): ").strip()
    chosen = [c.strip() for c in choices.split(",") if c.strip()]

    any_plotted = False
    for key, title, requires, fn, _ in ideas:
        if key in chosen:
            print(f"Rendering: {title}")
            fn()
            any_plotted = True

    if any_plotted:
        plt.show()
    else:
        print("No valid charts selected. Exiting.")

if __name__ == "__main__":
    main()
