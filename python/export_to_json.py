import pandas as pd
import json
import os
import numpy as np

# ── Configuration
BASE_DIR = r"c:\Users\LENOVO\Desktop\Hr project\HR_Analytics_Dashboard"
DATA_PATH = os.path.join(BASE_DIR, "data", "HR_Analytics_Master_Table.csv")
JSON_OUTPUT = os.path.join(BASE_DIR, "web-dashboard", "public", "data.json")

def clean_value(val):
    if pd.isna(val) or (isinstance(val, float) and np.isnan(val)):
        return 0
    return val

def export_for_dashboard():
    print("Exporting data for Dashboard...")
    
    if not os.path.exists(DATA_PATH):
        print(f"Error: {DATA_PATH} not found.")
        return

    # Load master table
    df = pd.read_csv(DATA_PATH)
    
    # Pre-process Hiring Date for HC Growth
    df["HireDate"] = pd.to_datetime(df["HireDate"], errors="coerce")
    df["Hire_Year"] = df["HireDate"].dt.year
    
    # 1. HC Growth Data
    # Ensure year is int and count is int
    hc_growth = df.groupby("Hire_Year").size().reset_index(name="Count")
    hc_growth["Hire_Year"] = hc_growth["Hire_Year"].fillna(0).astype(int)
    hc_growth = hc_growth.sort_values("Hire_Year").to_dict(orient="records")
    
    # 2. Employees Data
    cols_to_export = [
        "EmployeeID", "FirstName", "LastName", "Gender", "Age", 
        "Department", "JobRole", "Salary", "Experience_Level", 
        "Salary_Band", "Performance_Category", "Satisfaction_Category",
        "YearsAtCompany", "Attrition", "JobSatisfaction", "ManagerRating",
        "RatingLevel_Label", "SatisfactionLevel_Label"
    ]
    
    available_cols = [c for c in cols_to_export if c in df.columns]
    df_export = df[available_cols].copy()
    
    # Force fill na for everything based on type
    for col in df_export.columns:
        if df_export[col].dtype == object:
            df_export[col] = df_export[col].fillna("Unknown")
        else:
            df_export[col] = df_export[col].fillna(0)
    
    employees_data = df_export.to_dict(orient="records")
    
    # 3. Metadata
    avg_sat = df["JobSatisfaction"].mean() if "JobSatisfaction" in df.columns else 0
    avg_perf = df["ManagerRating"].mean() if "ManagerRating" in df.columns else 0
    
    final_json = {
        "employees": employees_data,
        "hc_growth": hc_growth,
        "metadata": {
            "last_updated": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
            "total_records": len(df),
            "avg_satisfaction": 0 if pd.isna(avg_sat) else float(avg_sat),
            "avg_performance": 0 if pd.isna(avg_perf) else float(avg_perf)
        }
    }
    
    # Final check: Convert any remaining NaN to null (None)
    # Using json.dumps with a custom encoder or just deep cleaning the dict
    def deep_clean(obj):
        if isinstance(obj, dict):
            return {k: deep_clean(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [deep_clean(i) for i in obj]
        if isinstance(obj, float) and np.isnan(obj):
            return 0
        return obj

    final_json = deep_clean(final_json)

    try:
        with open(JSON_OUTPUT, "w") as f:
            json.dump(final_json, f, indent=4)
        print(f"Dashboard data exported successfully to: {JSON_OUTPUT}")
    except Exception as e:
        print(f"Error exporting JSON: {e}")

if __name__ == "__main__":
    export_for_dashboard()
