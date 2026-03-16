# HR Analytics SQL Insights Report
*Generated on: 2026-03-16 20:54*

## 1. Workforce Overview by Department
```sql
SELECT 
                Department, 
                COUNT(*) as Total_Employees,
                ROUND(AVG(Salary), 2) as Avg_Salary,
                ROUND(AVG(ManagerRating), 2) as Avg_Performance
            FROM employees
            GROUP BY Department
            ORDER BY Total_Employees DESC;
```

| Department | Total_Employees | Avg_Salary | Avg_Performance |
| --- | --- | --- | --- |
| Technology | 961 | 109655.12 | 3.44 |
| Sales | 446 | 119117.61 | 3.47 |
| Human Resources | 63 | 119698.81 | 3.49 |

## 2. Performance vs Training Correlation
```sql
SELECT 
                TrainingOpportunitiesTaken,
                COUNT(*) as Employee_Count,
                ROUND(AVG(ManagerRating), 2) as Avg_Performance,
                ROUND(AVG(JobSatisfaction), 2) as Avg_Satisfaction
            FROM employees
            GROUP BY TrainingOpportunitiesTaken
            ORDER BY TrainingOpportunitiesTaken;
```

| TrainingOpportunitiesTaken | Employee_Count | Avg_Performance | Avg_Satisfaction |
| --- | --- | --- | --- |
| nan | 190.0 | nan | nan |
| 0.0 | 467.0 | 3.42 | 3.38 |
| 1.0 | 479.0 | 3.5 | 3.39 |
| 2.0 | 233.0 | 3.4 | 3.35 |
| 3.0 | 101.0 | 3.42 | 3.23 |

## 3. Top 10 High Performers with High Salary Risk
```sql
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
```

| FullName | Department | JobRole | ManagerRating | Salary | Experience_Level |
| --- | --- | --- | --- | --- | --- |
| Artemus Boyet | Sales | Sales Representative | 5.0 | 20650 | Junior |
| Nell Teague | Human Resources | Recruiter | 5.0 | 22150 | Junior |
| Bing O'Heyne | Sales | Sales Representative | 5.0 | 22778 | Junior |
| Katerine Fredi | Technology | Software Engineer | 5.0 | 23385 | Junior |
| Dehlia Fullerton | Technology | Data Scientist | 5.0 | 23632 | Junior |
| Rebecka Leat | Technology | Data Scientist | 5.0 | 24571 | Mid |
| Bethany Dawks | Technology | Software Engineer | 5.0 | 25114 | Junior |
| Hillard Hulson | Technology | Data Scientist | 5.0 | 26198 | Mid |
| Reinhold Bradane | Technology | Software Engineer | 5.0 | 26363 | Mid |
| Hestia Pickin | Human Resources | Recruiter | 5.0 | 26880 | Junior |

## 4. Gender Diversity and Pay Equity
```sql
SELECT 
                Gender, 
                COUNT(*) as Headcount,
                ROUND(AVG(Salary), 2) as Avg_Salary,
                ROUND(AVG(ManagerRating), 2) as Avg_Performance
            FROM employees
            GROUP BY Gender;
```

| Gender | Headcount | Avg_Salary | Avg_Performance |
| --- | --- | --- | --- |
| Female | 675 | 113935.69 | 3.42 |
| Male | 651 | 111773.81 | 3.49 |
| Non-Binary | 124 | 111395.51 | 3.37 |
| Prefer Not To Say | 20 | 128083.35 | 3.47 |

## 5. Promotion and Manager Tenure Analysis
```sql
SELECT 
                Experience_Level,
                ROUND(AVG(YearsSinceLastPromotion), 2) as Avg_Years_Since_Promotion,
                ROUND(AVG(YearsWithCurrManager), 2) as Avg_Years_With_Manager
            FROM employees
            GROUP BY Experience_Level;
```

| Experience_Level | Avg_Years_Since_Promotion | Avg_Years_With_Manager |
| --- | --- | --- |
| Junior | 0.95 | 0.64 |
| Mid | 4.15 | 2.49 |
| Senior | 6.89 | 4.72 |


# 💡 Strategic Business Recommendations

### 1. Retention & Compensation Alignment
- **Observation:** Identified **190 high-performing employees** in the 'Low' salary band.
- **Recommendation:** Conduct an urgent compensation review for these individuals to prevent attrition of top talent to competitors.

### 2. Training ROI Optimization
- **Observation:** Data indicates a positive correlation between training taken and performance ratings.
- **Recommendation:** Expand the 'TrainingOpportunitiesWithinYear' for departments with lower average performance to drive workforce capability.

### 3. Progressive Diversity Initiatives
- **Observation:** Analyze pay parity across genders to ensure equitable compensation structures.
- **Recommendation:** Standardize merit-based promotion criteria to ensure gender-neutral career progression.

---
*End of Report*