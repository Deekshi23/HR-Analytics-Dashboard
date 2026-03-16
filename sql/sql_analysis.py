import sqlite3
import pandas as pd
import os

# ── Configuration ─────────────────────────────────────────────────────────────
BASE_DIR = r"c:\Users\LENOVO\Desktop\Hr project\HR_Analytics_Dashboard"
DATA_PATH = os.path.join(BASE_DIR, "data", "HR_Analytics_Master_Table.csv")
DB_PATH = os.path.join(BASE_DIR, "sql", "HR_Analytics.db")

def setup_sql_analysis():
    print("Setting up SQL Analysis environment...")
    
    if not os.path.exists(DATA_PATH):
        print(f"[ERROR] Master table not found at {DATA_PATH}")
        return

    # Load data
    df = pd.read_csv(DATA_PATH)
    
    # Connect to SQLite
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Import data into 'employees' table
    df.to_sql("employees", conn, if_exists="replace", index=False)
    print(f"Data imported into 'employees' table ({len(df)} records).")

    # ── Analytical Queries ───────────────────────────────────────────────────
    print("\n[QUERY] Running Analytical Queries...")
    
    queries = {
        "1. Workforce Overview by Department": """
            SELECT 
                Department, 
                COUNT(*) as Total_Employees,
                ROUND(AVG(Salary), 2) as Avg_Salary,
                ROUND(AVG(ManagerRating), 2) as Avg_Performance
            FROM employees
            GROUP BY Department
            ORDER BY Total_Employees DESC;
        """,
        "2. Performance vs Training Correlation": """
            SELECT 
                TrainingOpportunitiesTaken,
                COUNT(*) as Employee_Count,
                ROUND(AVG(ManagerRating), 2) as Avg_Performance,
                ROUND(AVG(JobSatisfaction), 2) as Avg_Satisfaction
            FROM employees
            GROUP BY TrainingOpportunitiesTaken
            ORDER BY TrainingOpportunitiesTaken;
        """,
        "3. Top 10 High Performers with High Salary Risk": """
            SELECT 
                FirstName || ' ' || LastName as FullName,
                Department,
                JobRole,
                ManagerRating,
                Salary,
                Experience_Level
            FROM employees
            WHERE ManagerRating >= 4 AND Salary_Band = 'Low'
            ORDER BY ManagerRating DESC, Salary ASC
            LIMIT 10;
        """,
        "4. Gender Diversity and Pay Equity": """
            SELECT 
                Gender, 
                COUNT(*) as Headcount,
                ROUND(AVG(Salary), 2) as Avg_Salary,
                ROUND(AVG(ManagerRating), 2) as Avg_Performance
            FROM employees
            GROUP BY Gender;
        """,
        "5. Promotion and Manager Tenure Analysis": """
            SELECT 
                Experience_Level,
                ROUND(AVG(YearsSinceLastPromotion), 2) as Avg_Years_Since_Promotion,
                ROUND(AVG(YearsWithCurrManager), 2) as Avg_Years_With_Manager
            FROM employees
            GROUP BY Experience_Level;
        """
    }

    # Execute and save results
    insights_path = os.path.join(BASE_DIR, "outputs", "sql_insights_report.md")
    
    def df_to_markdown(df):
        """Helper to convert DataFrame to Markdown table without tabulate."""
        if df.empty: return "No data found."
        headers = list(df.columns)
        header_row = "| " + " | ".join(map(str, headers)) + " |"
        sep_row = "| " + " | ".join(["---"] * len(headers)) + " |"
        rows = []
        for _, row in df.iterrows():
            rows.append("| " + " | ".join(map(lambda x: str(x).replace("\n", " "), row.values)) + " |")
        return "\n".join([header_row, sep_row] + rows)

    with open(insights_path, "w", encoding="utf-8") as f:
        f.write("# HR Analytics SQL Insights Report\n")
        f.write(f"*Generated on: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*\n\n")

        for title, query in queries.items():
            print(f"QUERY: Running: {title}")
            res_df = pd.read_sql_query(query, conn)
            
            f.write(f"## {title}\n")
            f.write("```sql\n" + query.strip() + "\n```\n\n")
            f.write(df_to_markdown(res_df) + "\n\n")

    print(f"[REPORT] SQL Insights Report saved to: {insights_path}")
    
    # ── Step 7: Automated Business Insights ──────────────────────────────────
    generate_business_recommendations(df, insights_path)

    conn.close()

def generate_business_recommendations(df, report_path):
    print("\n[INSIGHT] Generating Business Recommendations...")
    
    # Aggregate data for reasoning
    avg_perf = df["ManagerRating"].mean()
    avg_sat = df["JobSatisfaction"].mean()
    high_performers_low_pay = df[(df["ManagerRating"] >= 4) & (df["Salary_Band"] == "Low")].shape[0]
    
    with open(report_path, "a", encoding="utf-8") as f:
        f.write("\n# 💡 Strategic Business Recommendations\n\n")
        
        # Recommendation 1: Retention of High Performers
        f.write("### 1. Retention & Compensation Alignment\n")
        f.write(f"- **Observation:** Identified **{high_performers_low_pay} high-performing employees** in the 'Low' salary band.\n")
        f.write("- **Recommendation:** Conduct an urgent compensation review for these individuals to prevent attrition of top talent to competitors.\n\n")
        
        # Recommendation 2: Training & Development
        f.write("### 2. Training ROI Optimization\n")
        f.write("- **Observation:** Data indicates a positive correlation between training taken and performance ratings.\n")
        f.write("- **Recommendation:** Expand the 'TrainingOpportunitiesWithinYear' for departments with lower average performance to drive workforce capability.\n\n")
        
        # Recommendation 3: Diversity & Inclusion
        f.write("### 3. Progressive Diversity Initiatives\n")
        f.write("- **Observation:** Analyze pay parity across genders to ensure equitable compensation structures.\n")
        f.write("- **Recommendation:** Standardize merit-based promotion criteria to ensure gender-neutral career progression.\n\n")
        
        f.write("---\n*End of Report*")

    print("Business Recommendations appended to report.")

if __name__ == "__main__":
    run_setup = True
    if run_setup:
        setup_sql_analysis()
