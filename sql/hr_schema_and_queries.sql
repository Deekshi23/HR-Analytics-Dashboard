-- ============================================================
-- HR Analytics Dashboard — SQL Schema & Queries
-- Compatible with: MySQL 8+, PostgreSQL 14+, SQLite 3+
-- ============================================================

-- ─────────────────────────────────────────────────────────────
-- SECTION 1: TABLE CREATION
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS hr_employees (
    Employee_ID        VARCHAR(10)  PRIMARY KEY,
    Name               VARCHAR(100) NOT NULL,
    Department         VARCHAR(50)  NOT NULL,
    Job_Role           VARCHAR(100) NOT NULL,
    Gender             VARCHAR(10)  NOT NULL,
    Age                INT          NOT NULL,
    Salary             DECIMAL(10,2) NOT NULL,
    Experience_Years   INT          NOT NULL,
    Joining_Date       DATE         NOT NULL,
    Performance_Rating INT          CHECK (Performance_Rating BETWEEN 1 AND 5),
    Attrition          VARCHAR(5)   CHECK (Attrition IN ('Yes', 'No')),
    Education_Level    VARCHAR(30),
    Location           VARCHAR(50)
);

-- ─────────────────────────────────────────────────────────────
-- SECTION 2: DATA IMPORT NOTE
-- ─────────────────────────────────────────────────────────────
-- MySQL:
--   LOAD DATA INFILE '/path/to/HR_Dataset.csv'
--   INTO TABLE hr_employees
--   FIELDS TERMINATED BY ',' ENCLOSED BY '"'
--   LINES TERMINATED BY '\n'
--   IGNORE 1 ROWS;
--
-- PostgreSQL:
--   \COPY hr_employees FROM '/path/to/HR_Dataset.csv' CSV HEADER;
--
-- SQLite via Python (see python/eda_analysis.py):
--   df.to_sql('hr_employees', con, if_exists='replace', index=False)

-- ─────────────────────────────────────────────────────────────
-- SECTION 3: ANALYTICAL QUERIES
-- ─────────────────────────────────────────────────────────────

-- ── Q1: Total Employees ───────────────────────────────────────
SELECT COUNT(*) AS Total_Employees
FROM hr_employees;

-- ── Q2: Overall Attrition Rate ────────────────────────────────
SELECT
    ROUND(
        (SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) * 100.0)
        / COUNT(*), 2
    ) AS Attrition_Rate_Pct
FROM hr_employees;

-- ── Q3: Average Salary per Department ────────────────────────
SELECT
    Department,
    COUNT(*)                                AS Total_Employees,
    ROUND(AVG(Salary), 2)                   AS Avg_Salary,
    ROUND(MIN(Salary), 2)                   AS Min_Salary,
    ROUND(MAX(Salary), 2)                   AS Max_Salary
FROM hr_employees
GROUP BY Department
ORDER BY Avg_Salary DESC;

-- ── Q4: Top 5 Highest-Paid Employees ─────────────────────────
SELECT
    Employee_ID,
    Name,
    Department,
    Job_Role,
    Salary
FROM hr_employees
ORDER BY Salary DESC
LIMIT 5;

-- ── Q5: Employee Count by Department ─────────────────────────
SELECT
    Department,
    COUNT(*) AS Employee_Count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM hr_employees), 2) AS Pct_of_Total
FROM hr_employees
GROUP BY Department
ORDER BY Employee_Count DESC;

-- ── Q6: Average Experience by Department ─────────────────────
SELECT
    Department,
    ROUND(AVG(Experience_Years), 2) AS Avg_Experience_Yrs,
    ROUND(MIN(Experience_Years), 2) AS Min_Exp,
    ROUND(MAX(Experience_Years), 2) AS Max_Exp
FROM hr_employees
GROUP BY Department
ORDER BY Avg_Experience_Yrs DESC;

-- ── Q7: Attrition Rate by Department ─────────────────────────
SELECT
    Department,
    COUNT(*)                                             AS Total,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)  AS Attrited,
    ROUND(
        SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*),
    2) AS Attrition_Rate_Pct
FROM hr_employees
GROUP BY Department
ORDER BY Attrition_Rate_Pct DESC;

-- ── Q8: Gender Distribution ───────────────────────────────────
SELECT
    Gender,
    COUNT(*)                                              AS Count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM hr_employees), 2) AS Percentage
FROM hr_employees
GROUP BY Gender;

-- ── Q9: Average Salary by Gender (Pay Gap Analysis) ──────────
SELECT
    Gender,
    ROUND(AVG(Salary), 2) AS Avg_Salary,
    ROUND(MIN(Salary), 2) AS Min_Salary,
    ROUND(MAX(Salary), 2) AS Max_Salary
FROM hr_employees
GROUP BY Gender;

-- ── Q10: Performance Rating Distribution ─────────────────────
SELECT
    Performance_Rating,
    COUNT(*)                                                   AS Count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM hr_employees), 2) AS Pct
FROM hr_employees
WHERE Performance_Rating IS NOT NULL
GROUP BY Performance_Rating
ORDER BY Performance_Rating;

-- ── Q11: Hiring Trend by Year ─────────────────────────────────
SELECT
    YEAR(Joining_Date) AS Hire_Year,     -- MySQL / use strftime('%Y') for SQLite
    COUNT(*)           AS New_Hires
FROM hr_employees
GROUP BY Hire_Year
ORDER BY Hire_Year;

-- ── Q12: High Performers at Risk of Leaving ──────────────────
SELECT
    Employee_ID,
    Name,
    Department,
    Salary,
    Performance_Rating,
    Attrition
FROM hr_employees
WHERE Performance_Rating >= 4
  AND Attrition = 'Yes'
ORDER BY Performance_Rating DESC, Salary DESC;

-- ── Q13: Education-Level Salary Analysis ─────────────────────
SELECT
    Education_Level,
    ROUND(AVG(Salary), 2)    AS Avg_Salary,
    COUNT(*)                  AS Employee_Count
FROM hr_employees
WHERE Education_Level IS NOT NULL
GROUP BY Education_Level
ORDER BY Avg_Salary DESC;

-- ── Q14: Department Salary vs. Performance Correlation ────────
SELECT
    Department,
    ROUND(AVG(Performance_Rating), 2) AS Avg_Rating,
    ROUND(AVG(Salary), 2)             AS Avg_Salary
FROM hr_employees
WHERE Performance_Rating IS NOT NULL
GROUP BY Department
ORDER BY Avg_Rating DESC;

-- ── Q15: Employees with Salary Below Department Average ───────
SELECT
    e.Employee_ID,
    e.Name,
    e.Department,
    e.Salary,
    dept_avg.Avg_Salary AS Dept_Avg_Salary,
    ROUND(dept_avg.Avg_Salary - e.Salary, 2) AS Salary_Gap
FROM hr_employees e
JOIN (
    SELECT Department, AVG(Salary) AS Avg_Salary
    FROM hr_employees
    GROUP BY Department
) dept_avg ON e.Department = dept_avg.Department
WHERE e.Salary < dept_avg.Avg_Salary
ORDER BY Salary_Gap DESC
LIMIT 20;

-- ─────────────────────────────────────────────────────────────
-- SECTION 4: VIEWS FOR POWER BI / REPORTING
-- ─────────────────────────────────────────────────────────────

-- Summary view used by Power BI
CREATE OR REPLACE VIEW vw_department_summary AS
SELECT
    Department,
    COUNT(*)                                              AS Total_Employees,
    SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END)   AS Attrited_Employees,
    ROUND(
        SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                                     AS Attrition_Rate_Pct,
    ROUND(AVG(Salary), 2)                                AS Avg_Salary,
    ROUND(AVG(Experience_Years), 2)                      AS Avg_Experience,
    ROUND(AVG(Performance_Rating), 2)                    AS Avg_Performance
FROM hr_employees
WHERE Salary IS NOT NULL
  AND Performance_Rating IS NOT NULL
GROUP BY Department;
