"""
HR Analytics Dashboard — Dataset Generator
Generates a realistic HR dataset with 500 employees.
Run this script once to produce HR_Dataset.csv.
"""

import pandas as pd
import numpy as np
import random
from datetime import date, timedelta

random.seed(42)
np.random.seed(42)

# ── Constants ──────────────────────────────────────────────────────────────────
N = 500

DEPARTMENTS = {
    "Engineering":    ["Software Engineer", "Data Engineer", "DevOps Engineer", "QA Engineer"],
    "HR":             ["HR Manager", "HR Executive", "Talent Acquisition Specialist"],
    "Finance":        ["Financial Analyst", "Accountant", "CFO"],
    "Marketing":      ["Marketing Manager", "SEO Analyst", "Content Strategist"],
    "Sales":          ["Sales Executive", "Account Manager", "Sales Manager"],
    "Operations":     ["Operations Manager", "Logistics Coordinator", "Supply Chain Analyst"],
    "IT":             ["IT Support", "System Administrator", "Network Engineer"],
    "Legal":          ["Legal Counsel", "Compliance Officer"],
}

EDUCATION = ["High School", "Bachelor's", "Master's", "PhD"]
LOCATIONS  = ["New York", "Chicago", "Austin", "Seattle", "Boston", "San Francisco", "Dallas"]
GENDERS    = ["Male", "Female"]
RATINGS    = [1, 2, 3, 4, 5]

# Salary ranges per department (min, max)
SALARY_RANGE = {
    "Engineering": (75_000, 180_000),
    "HR":          (45_000,  90_000),
    "Finance":     (60_000, 150_000),
    "Marketing":   (50_000, 110_000),
    "Sales":       (40_000, 120_000),
    "Operations":  (45_000,  95_000),
    "IT":          (55_000, 130_000),
    "Legal":       (80_000, 160_000),
}

# Attrition probability per department
ATTRITION_PROB = {
    "Engineering": 0.18,
    "HR":          0.25,
    "Finance":     0.12,
    "Marketing":   0.22,
    "Sales":       0.30,
    "Operations":  0.20,
    "IT":          0.15,
    "Legal":       0.10,
}

# ── Data Generation ────────────────────────────────────────────────────────────
first_names = [
    "James","Mary","Robert","Patricia","John","Jennifer","Michael","Linda",
    "William","Barbara","David","Susan","Richard","Jessica","Joseph","Sarah",
    "Thomas","Karen","Charles","Lisa","Christopher","Nancy","Daniel","Betty",
    "Matthew","Margaret","Anthony","Sandra","Mark","Ashley","Donald","Dorothy",
    "Steven","Kimberly","Paul","Emily","Andrew","Donna","Joshua","Carol",
    "Kenneth","Michelle","Kevin","Amanda","Brian","Melissa","George","Deborah",
    "Timothy","Stephanie","Ronald","Rebecca","Jose","Laura","Eric","Sharon",
    "Jeffrey","Cynthia","Ryan","Kathleen","Jacob","Amy","Gary","Angela",
    "Nicholas","Shirley","Eric","Anna","Jonathan","Brenda","Stephen","Pamela",
    "Larry","Emma","Justin","Virginia","Scott","Katherine","Brandon","Christine",
    "Benjamin","Diane","Samuel","Janet","Raymond","Catherine","Gregory","Maria",
    "Frank","Heather","Alexander","Julie","Patrick","Joyce","Raymond","Evelyn",
]

last_names = [
    "Smith","Johnson","Williams","Brown","Jones","Garcia","Miller","Davis",
    "Rodriguez","Martinez","Hernandez","Lopez","Gonzalez","Wilson","Anderson",
    "Thomas","Taylor","Moore","Jackson","Martin","Lee","Perez","Thompson",
    "White","Harris","Sanchez","Clark","Ramirez","Lewis","Robinson","Walker",
    "Young","Allen","King","Wright","Scott","Torres","Nguyen","Hill","Flores",
    "Green","Adams","Nelson","Baker","Hall","Rivera","Campbell","Mitchell",
    "Carter","Roberts","Turner","Phillips","Evans","Parker","Collins","Edwards",
    "Stewart","Flores","Morris","Rogers","Reed","Cook","Morgan","Bell","Murphy",
    "Bailey","Rivera","Cooper","Richardson","Cox","Howard","Ward","Torres",
    "Peterson","Gray","Ramirez","James","Watson","Brooks","Kelly","Sanders",
    "Price","Bennett","Wood","Barnes","Ross","Henderson","Coleman","Jenkins",
    "Perry","Powell","Long","Patterson","Hughes","Flores","Washington","Butler",
]

rows = []
used_ids = set()

for i in range(N):
    # Employee ID
    emp_id = f"EMP{random.randint(1000, 9999)}"
    while emp_id in used_ids:
        emp_id = f"EMP{random.randint(1000, 9999)}"
    used_ids.add(emp_id)

    # Name
    name = f"{random.choice(first_names)} {random.choice(last_names)}"

    # Department & Role
    dept = random.choices(
        list(DEPARTMENTS.keys()),
        weights=[30, 8, 10, 10, 15, 10, 12, 5],
        k=1
    )[0]
    role = random.choice(DEPARTMENTS[dept])

    # Demographics
    gender = random.choices(GENDERS, weights=[55, 45], k=1)[0]
    age    = int(np.random.normal(35, 8))
    age    = max(22, min(60, age))

    # Experience
    exp_max = max(1, age - 22)
    exp     = int(np.random.uniform(1, min(exp_max, 25)))

    # Joining Date
    joining_year  = date.today().year - exp - random.randint(0, 1)
    joining_month = random.randint(1, 12)
    joining_day   = random.randint(1, 28)
    joining_date  = date(joining_year, joining_month, joining_day)

    # Salary (experience-adjusted)
    sal_min, sal_max = SALARY_RANGE[dept]
    base_salary = sal_min + (sal_max - sal_min) * (exp / 25)
    salary = int(np.random.normal(base_salary, base_salary * 0.10))
    salary = max(sal_min, min(sal_max, salary))
    # Gender pay gap (subtle, for realism)
    if gender == "Female":
        salary = int(salary * random.uniform(0.88, 0.98))

    # Performance Rating
    if salary > sal_min + (sal_max - sal_min) * 0.7:
        perf = random.choices(RATINGS, weights=[5, 10, 25, 40, 20], k=1)[0]
    else:
        perf = random.choices(RATINGS, weights=[10, 20, 35, 25, 10], k=1)[0]

    # Attrition
    attr_prob = ATTRITION_PROB[dept]
    if perf <= 2:
        attr_prob += 0.15
    if salary < sal_min + (sal_max - sal_min) * 0.3:
        attr_prob += 0.10
    attrition = "Yes" if random.random() < attr_prob else "No"

    # Education
    edu_weights = [5, 50, 35, 10]
    education = random.choices(EDUCATION, weights=edu_weights, k=1)[0]

    location = random.choice(LOCATIONS)

    rows.append({
        "Employee_ID":        emp_id,
        "Name":               name,
        "Department":         dept,
        "Job_Role":           role,
        "Gender":             gender,
        "Age":                age,
        "Salary":             salary,
        "Experience_Years":   exp,
        "Joining_Date":       joining_date.strftime("%Y-%m-%d"),
        "Performance_Rating": perf,
        "Attrition":          attrition,
        "Education_Level":    education,
        "Location":           location,
    })

df = pd.DataFrame(rows)

# ── Deliberately introduce messy data for cleaning demo ───────────────────────
# Duplicate 10 rows
dup_idx = random.sample(range(N), 10)
duplicates = df.iloc[dup_idx].copy()
df = pd.concat([df, duplicates], ignore_index=True)

# Missing values in 15 rows
for col in ["Salary", "Performance_Rating", "Education_Level"]:
    miss_idx = random.sample(range(len(df)), 15)
    df.loc[miss_idx, col] = np.nan

# Inconsistent department names
inconsistent_idx = random.sample(range(len(df)), 20)
mappings = {
    "Engineering": ["engineering", "Engg", "ENGINEERING"],
    "HR":           ["hr", "H.R.", "Human Resources"],
    "Finance":      ["finance", "Fin", "FINANCE"],
    "Sales":        ["sales", "SALES", "Sales Dept"],
}
for idx in inconsistent_idx:
    dept_val = df.loc[idx, "Department"]
    if dept_val in mappings:
        df.loc[idx, "Department"] = random.choice(mappings[dept_val])

# Save
output_path = r"c:\Users\LENOVO\Desktop\Hr project\HR_Analytics_Dashboard\data\HR_Dataset.csv"
df.to_csv(output_path, index=False)
print(f"Dataset generated: {len(df)} rows saved to {output_path}")
print(df.head(3).to_string())
