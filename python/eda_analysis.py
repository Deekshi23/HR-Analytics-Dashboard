import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import json

# ── Configuration & Aesthetics ────────────────────────────────────────────────
BASE_DIR = r"c:\Users\LENOVO\Desktop\Hr project\HR_Analytics_Dashboard"
DATA_PATH = os.path.join(BASE_DIR, "data", "HR_Analytics_Master_Table.csv")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Premium Color Palette (Vibrant Dark Theme)
COLORS = ["#00d2ff", "#ff007f", "#39ff14", "#ffea00", "#ff6700", "#8a2be2"]
BG_COLOR = "#0f172a"  # Slate 900
TEXT_COLOR = "#f8fafc" # Slate 50
GRID_COLOR = "#334155" # Slate 700

# Set Matplotlib Defaults
plt.rcParams.update({
    "figure.facecolor": BG_COLOR,
    "axes.facecolor": BG_COLOR,
    "axes.edgecolor": GRID_COLOR,
    "axes.labelcolor": TEXT_COLOR,
    "xtick.color": TEXT_COLOR,
    "ytick.color": TEXT_COLOR,
    "grid.color": GRID_COLOR,
    "text.color": TEXT_COLOR,
})

def save_premium_fig(fig, filename):
    path = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(path, dpi=300, bbox_inches="tight", facecolor=BG_COLOR)
    print(f"Saved: {filename}")
    plt.close(fig)

def run_advanced_eda():
    print("Starting Advanced HR Analytics EDA...")

    # Load Data
    if not os.path.exists(DATA_PATH):
        print(f"[ERROR] Error: {DATA_PATH} not found.")
        return

    df = pd.read_csv(DATA_PATH)
    print(f"[DATA] Dataset loaded: {df.shape[0]} employees, {df.shape[1]} metrics.")

    # 1. Workforce Composition (Department & Gender)
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    
    # Dept Distribution
    dept_counts = df["Department"].value_counts().sort_values()
    axes[0].barh(dept_counts.index, dept_counts.values, color=COLORS[0], edgecolor="white", alpha=0.8)
    axes[0].set_title("Employee Distribution by Department", fontsize=14, fontweight="bold")
    axes[0].grid(axis="x", linestyle="--", alpha=0.3)

    # Gender Split
    gender_counts = df["Gender"].value_counts()
    axes[1].pie(gender_counts, labels=gender_counts.index, autopct='%1.1f%%', 
                colors=[COLORS[1], COLORS[0], COLORS[2]], startangle=140, 
                wedgeprops={'edgecolor': BG_COLOR, 'linewidth': 3})
    axes[1].set_title("Workforce Gender Diversity", fontsize=14, fontweight="bold")
    
    save_premium_fig(fig, "workforce_composition.png")

    # 2. Performance vs Satisfaction Matrix
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.scatterplot(data=df, x="JobSatisfaction", y="ManagerRating", hue="Department", 
                    palette=COLORS, s=100, alpha=0.6, ax=ax)
    # Add some jittering for better visibility
    sns.regplot(data=df, x="JobSatisfaction", y="ManagerRating", scatter=False, 
                color="#f8fafc", line_kws={"linestyle": "--", "alpha": 0.5}, ax=ax)
    
    ax.set_title("Performance vs. Job Satisfaction Correlation", fontsize=16, fontweight="bold")
    ax.set_xlabel("Job Satisfaction (1-5)", fontsize=12)
    ax.set_ylabel("Manager Performance Rating (1-5)", fontsize=12)
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(alpha=0.2)
    
    save_premium_fig(fig, "perf_vs_sat.png")

    # 3. Salary Distribution by Experience Level
    fig, ax = plt.subplots(figsize=(12, 7))
    sns.boxplot(data=df, x="Experience_Level", y="Salary", hue="Gender", 
                palette=[COLORS[1], COLORS[0], COLORS[2]], ax=ax)
    ax.set_title("Salary Bands by Experience & Gender", fontsize=16, fontweight="bold")
    ax.set_ylabel("Salary (USD)", fontsize=12)
    ax.set_xlabel("Experience Level", fontsize=12)
    ax.grid(axis="y", alpha=0.2)
    
    save_premium_fig(fig, "salary_experience_analysis.png")

    # 4. Attrition Drivers
    if "Attrition" in df.columns:
        # Convert Attrition to binary
        df["Attrition_Binary"] = df["Attrition"].apply(lambda x: 1 if x == "Yes" else 0)
        
        # Attrition by Salary Band
        fig, ax = plt.subplots(figsize=(10, 6))
        attr_salary = df.groupby("Salary_Band")["Attrition_Binary"].mean() * 100
        sns.barplot(x=attr_salary.index, y=attr_salary.values, palette="rocket", ax=ax)
        ax.set_title("Attrition Rate by Salary Band", fontsize=14, fontweight="bold")
        ax.set_ylabel("Attrition Rate (%)", fontsize=12)
        ax.set_ylim(0, max(attr_salary.values) * 1.2)
        
        for i, v in enumerate(attr_salary.values):
            ax.text(i, v + 0.5, f"{v:.1f}%", ha='center', fontweight='bold')
            
        save_premium_fig(fig, "attrition_by_salary.png")

    # 5. Training Impact (TrainingTaken vs Performance)
    fig, ax = plt.subplots(figsize=(10, 6))
    training_perf = df.groupby("TrainingOpportunitiesTaken")["ManagerRating"].mean()
    ax.plot(training_perf.index, training_perf.values, marker='o', color=COLORS[3], linewidth=3, markersize=10)
    ax.fill_between(training_perf.index, training_perf.values, alpha=0.2, color=COLORS[3])
    ax.set_title("Impact of Training on Performance", fontsize=14, fontweight="bold")
    ax.set_xlabel("Training Opportunities Taken", fontsize=12)
    ax.set_ylabel("Average Performance Rating", fontsize=12)
    ax.grid(alpha=0.3)
    
    save_premium_fig(fig, "training_impact.png")

    # ── Statistical Analysis ─────────────────────────────────────────────────
    print("\n[STATS] Performing Statistical Tests...")
    
    # 1. Pearson Correlation: Satisfaction vs Performance
    corr, p_val = stats.pearsonr(df["JobSatisfaction"], df["ManagerRating"])
    print(f"  - Correlation (Satisfaction/Performance): {corr:.3f} (p={p_val:.4f})")
    
    # 2. T-Test: Salary difference by Gender
    males = df[df["Gender"] == "Male"]["Salary"]
    females = df[df["Gender"] == "Female"]["Salary"]
    t_stat, p_val_gender = stats.ttest_ind(males, females)
    print(f"  - Gender Salary T-Test: p={p_val_gender:.4f}")

    # ── Exporting Insights Summary ───────────────────────────────────────────
    summary = {
        "total_employees": int(df.shape[0]),
        "avg_salary": float(df["Salary"].mean()),
        "avg_tenure": float(df["YearsAtCompany"].mean()),
        "gender_split": df["Gender"].value_counts(normalize=True).to_dict(),
        "top_performing_dept": df.groupby("Department")["ManagerRating"].mean().idxmax(),
        "high_attrition_risk_dept": df.groupby("Department")["Attrition_Binary"].mean().idxmax() if "Attrition_Binary" in df.columns else "N/A",
        "correlation_satisfaction_performance": float(corr),
        "gender_pay_gap_p_value": float(p_val_gender)
    }
    
    # Save as JSON for Dashboard
    json_path = os.path.join(BASE_DIR, "outputs", "eda_insights.json")
    with open(json_path, "w") as f:
        json.dump(summary, f, indent=4)
    print(f"[JSON] Insights exported to JSON: {json_path}")

    # Save as Markdown Text File
    report_path = os.path.join(BASE_DIR, "outputs", "eda_report.md")
    with open(report_path, "w") as f:
        f.write("# HR Analytics EDA Report\n\n")
        f.write(f"**Generated on:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}\n\n")
        f.write("## Key KPIs\n")
        f.write(f"- **Total Headcount:** {summary['total_employees']}\n")
        f.write(f"- **Average Salary:** ${summary['avg_salary']:,.2f}\n")
        f.write(f"- **Average Tenure:** {summary['avg_tenure']:.1f} years\n")
        f.write(f"- **Top Dept (Performance):** {summary['top_performing_dept']}\n\n")
        f.write("## Visualizations Summary\n")
        f.write("1. **Workforce Composition:** Balanced view of department and gender splits.\n")
        f.write("2. **Performance vs Satisfaction:** Explores the link between morale and output.\n")
        f.write("3. **Salary Bands:** Provides visibility into pay equity and progression.\n")
        f.write("4. **Attrition Drivers:** Identifies core factors leading to turnover.\n")
        f.write("5. **Training Impact:** Validates the ROI of professional development.\n")

    print(f"[REPORT] Full report saved to: {report_path}")
    print("\nAdvanced EDA Complete!")

if __name__ == "__main__":
    run_advanced_eda()
