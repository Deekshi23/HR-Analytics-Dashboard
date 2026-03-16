import pandas as pd
import numpy as np
import json
import os
import math


class SafeEncoder(json.JSONEncoder):
    """JSON encoder that converts numpy types and NaN to JSON-safe values."""
    def default(self, obj):
        if pd.isna(obj):  # Catch pandas NaT and NaN
            return None
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            if math.isnan(obj) or math.isinf(obj):
                return None
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, pd.Timestamp):
            return str(obj)
        return super().default(obj)

def scrub_nans(obj):
    """Recursively scrub any remaining NaN floats from dicts/lists."""
    if isinstance(obj, dict):
        return {k: scrub_nans(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [scrub_nans(v) for v in obj]
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
    return obj


def convert_csv_to_json():
    base_dir = r"c:\Users\LENOVO\Desktop\Hr project"

    # ── 1. Load all CSVs ──────────────────────────────────────────────────
    try:
        df_emp  = pd.read_csv(os.path.join(base_dir, "Employee.csv"))
        df_perf = pd.read_csv(os.path.join(base_dir, "PerformanceRating.csv"))
        df_edu  = pd.read_csv(os.path.join(base_dir, "EducationLevel.csv"))
        df_rat  = pd.read_csv(os.path.join(base_dir, "RatingLevel.csv"))
        df_sat  = pd.read_csv(os.path.join(base_dir, "SatisfiedLevel.csv"))
    except Exception as e:
        print(f"Error loading CSVs: {e}")
        return

    # ── 2. Clean Employee Data ─────────────────────────────────────────────
    df_emp = df_emp.drop_duplicates(subset="EmployeeID", keep="first").copy()

    # ── 3. Process Performance Ratings – latest review per employee ────────
    df_perf["ReviewDate"] = pd.to_datetime(df_perf["ReviewDate"], errors="coerce")
    df_perf_latest = (
        df_perf.sort_values("ReviewDate")
               .groupby("EmployeeID")
               .tail(1)
               .copy()
    )

    # ── 4. Join Descriptive Lookup Tables ─────────────────────────────────
    df_emp = df_emp.merge(df_edu, left_on="Education", right_on="EducationLevelID", how="left")
    df_perf_latest = df_perf_latest.merge(df_rat, left_on="ManagerRating",  right_on="RatingID",       how="left")
    df_perf_latest = df_perf_latest.merge(df_sat, left_on="JobSatisfaction", right_on="SatisfactionID", how="left")

    # ── 5. Merge Employee + Performance ───────────────────────────────────
    df_final = df_emp.merge(df_perf_latest, on="EmployeeID", how="left")

    # ── 6. Derive helper columns ──────────────────────────────────────────
    df_final["Hire_Year"] = (
        pd.to_datetime(df_final["HireDate"], errors="coerce")
          .dt.year
          .fillna(2022)
          .astype(int)
    )

    # ── 7. Global NaN fill – numeric → 0, text → "Unknown" ───────────────
    num_cols = df_final.select_dtypes(include=[np.number]).columns
    df_final[num_cols] = df_final[num_cols].fillna(0)

    obj_cols = df_final.select_dtypes(include=["object"]).columns
    df_final[obj_cols] = df_final[obj_cols].fillna("Unknown")

    # ── 8. Business-logic fields ──────────────────────────────────────────
    df_final["Performance_Rating"] = df_final["ManagerRating"].apply(
        lambda x: int(x) if x > 0 else 3
    )

    dept_map = {"hr": "HR", "human resources": "HR", "technology": "Engineering", "it": "IT"}
    df_final["Department"] = df_final["Department"].str.strip().apply(
        lambda x: dept_map.get(x.lower(), x) if isinstance(x, str) else x
    )

    # ── 9. Final per-cell NaN scrub before serialisation ──────────────────
    for col in df_final.select_dtypes(include=[np.number]).columns:
        df_final[col] = df_final[col].apply(
            lambda x: None if isinstance(x, float) and (math.isnan(x) or math.isinf(x)) else x
        )

    records = df_final.to_dict(orient="records")
    records = scrub_nans(records) # Aggressive scrub

    hc_growth = (
        df_final.groupby("Hire_Year")
                .size()
                .reset_index()
                .rename(columns={0: "Count"})
                .to_dict(orient="records")
    )
    hc_growth = scrub_nans(hc_growth)

    json_data = {"employees": records, "hc_growth": hc_growth}

    # ── 10. Write JSON ────────────────────────────────────────────────────
    output_dir = os.path.join(base_dir, "HR_Analytics_Dashboard", "web-dashboard", "public")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "data.json")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=2, cls=SafeEncoder, allow_nan=False)

    print(f"✅ Integrated {len(df_final)} employee records.")
    print(f"📁 Saved to {output_path}")

    # ── 11. Validate the written file ────────────────────────────────────
    with open(output_path, "r", encoding="utf-8") as f:
        check = json.load(f)
    print(f"✅ JSON validation passed – {len(check['employees'])} records, {len(check['hc_growth'])} hire-year entries.")


if __name__ == "__main__":
    convert_csv_to_json()
