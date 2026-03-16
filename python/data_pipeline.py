import pandas as pd
import numpy as np
import os

def run_data_pipeline():
    base_dir = r"c:\Users\LENOVO\Desktop\Hr project"
    project_dir = os.path.join(base_dir, "HR_Analytics_Dashboard")
    data_dir = base_dir
    output_dir = os.path.join(project_dir, "data")
    
    os.makedirs(output_dir, exist_ok=True)

    print("Starting HR Analytics Data Pipeline...")

    # STEP 1: Data Loading
    print("[LOAD] Loading datasets...")
    try:
        df_emp = pd.read_csv(os.path.join(data_dir, "Employee.csv"))
        df_edu = pd.read_csv(os.path.join(data_dir, "EducationLevel.csv"))
        df_perf = pd.read_csv(os.path.join(data_dir, "PerformanceRating.csv"))
        df_rat = pd.read_csv(os.path.join(data_dir, "RatingLevel.csv"))
        df_sat = pd.read_csv(os.path.join(data_dir, "SatisfiedLevel.csv"))
    except Exception as e:
        print(f"[ERROR] Error loading CSVs: {e}")
        return

    # STEP 1.1: Data Cleaning
    print("[CLEAN] Cleaning data...")
    # Standardize column names (strip whitespace)
    for df in [df_emp, df_edu, df_perf, df_rat, df_sat]:
        df.columns = df.columns.str.strip()

    # Handle duplicates in Employee
    df_emp = df_emp.drop_duplicates(subset="EmployeeID", keep="first")

    # Handle missing values
    df_emp["Salary"] = df_emp["Salary"].fillna(df_emp["Salary"].median())
    
    # Correct data types
    df_perf["ReviewDate"] = pd.to_datetime(df_perf["ReviewDate"], errors="coerce")
    
    # Use the latest performance review for each employee
    df_perf_latest = df_perf.sort_values("ReviewDate").groupby("EmployeeID").tail(1).copy()

    # STEP 2: Data Integration
    print("[JOIN] Integrating datasets...")
    
    # Join Employee with EducationLevel (Note: Employee.csv uses 'Education' as the ID column)
    df_master = df_emp.merge(df_edu, left_on="Education", right_on="EducationLevelID", how="left")
    
    # Join with latest PerformanceRating
    df_master = df_master.merge(df_perf_latest, on="EmployeeID", how="left")
    
    # Map RatingLevel
    df_master = df_master.merge(df_rat, left_on="ManagerRating", right_on="RatingID", how="left")
    
    # Map SatisfactionLevel
    df_master = df_master.merge(df_sat, left_on="JobSatisfaction", right_on="SatisfactionID", how="left")
    
    # Handle Satisfaction Level specific mapping cleanup
    df_master["RatingLevel_Label"] = df_master["RatingLevel"].fillna("Unknown")
    df_master["SatisfactionLevel_Label"] = df_master["SatisfactionLevel"].fillna("Unknown")

    # STEP 3: Feature Engineering
    print("[FE] Engineering features...")
    
    # 1. Experience Level
    def get_exp_level(years):
        if years <= 3: return "Junior"
        if years <= 7: return "Mid"
        return "Senior"
    
    df_master["Experience_Level"] = df_master["YearsAtCompany"].apply(get_exp_level)
    
    # 2. Salary Band
    q1, q3 = df_master["Salary"].quantile([0.33, 0.66])
    def get_salary_band(salary):
        if salary <= q1: return "Low"
        if salary <= q3: return "Medium"
        return "High"
    
    df_master["Salary_Band"] = df_master["Salary"].apply(get_salary_band)

    # 3. Performance Category
    def get_perf_cat(rating):
        if rating >= 4: return "High Performer"
        if rating >= 3: return "Average"
        return "Needs Improvement"
    
    df_master["Performance_Category"] = df_master["ManagerRating"].apply(get_perf_cat)

    # 4. Satisfaction Category
    def get_sat_cat(score):
        if score >= 4: return "Highly Satisfied"
        if score >= 3: return "Satisfied"
        return "Dissatisfied"
    
    df_master["Satisfaction_Category"] = df_master["JobSatisfaction"].apply(get_sat_cat)

    # Save final dataset
    master_path = os.path.join(output_dir, "HR_Analytics_Master_Table.csv")
    df_master.to_csv(master_path, index=False)

    print(f"Data Pipeline complete!")
    print(f"Final Master Table saved to: {master_path}")
    print(f"Master Table Shape: {df_master.shape}")

if __name__ == "__main__":
    run_data_pipeline()
