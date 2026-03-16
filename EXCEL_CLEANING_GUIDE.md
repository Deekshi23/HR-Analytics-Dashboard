# Excel Data Cleaning Guide — HR Analytics Dashboard
# =====================================================
# Perform these steps on HR_Dataset.csv opened in Excel.
# Best done in sequence before loading into Power BI or SQL.

---

## Step 1: Open and Inspect the Data

1. Open `HR_Dataset.csv` in Excel
2. Press **Ctrl + End** to identify the last data row (should be ~510 with duplicates)
3. Check column headers in Row 1: ensure all 13 columns are present
4. Press **Ctrl + Shift + End** to select the used range, then check the status bar

---

## Step 2: Remove Duplicate Rows

1. Click any cell within the data
2. Go to **Data** → **Remove Duplicates**
3. In the dialog, check **"Select All"**, then ensure **Employee_ID** is selected
4. Click **OK**

> 💡 Expected: ~10 duplicate rows removed (based on generated dataset)

**Verify:**
```excel
=COUNTIF(A:A, A2)    → Should return 1 for every Employee_ID
```

---

## Step 3: Handle Missing Values

### 3a. Identify Missing Values
Select all data and press **Ctrl + G → Special → Blanks** to highlight empty cells.

Count blanks per column:
```excel
=COUNTBLANK(G2:G511)    → Count blanks in Salary column
=COUNTBLANK(J2:J511)    → Count blanks in Performance_Rating
=COUNTBLANK(L2:L511)    → Count blanks in Education_Level
```

### 3b. Fill Missing Salary with Department Average
1. Create a helper column (P) with Department Average Salary:
```excel
=AVERAGEIF($C$2:$C$511, C2, $G$2:$G$511)
```
2. Fill missing Salary cells:
```excel
=IF(G2="", AVERAGEIF($C$2:$C$511, C2, $G$2:$G$511), G2)
```
3. Copy-paste the helper column values back to Salary, then delete helper column

### 3c. Fill Missing Performance Rating
Use the overall median:
```excel
=IF(J2="", MEDIAN($J$2:$J$511), J2)
```

### 3d. Fill Missing Education Level
Default to "Bachelor's":
```excel
=IF(L2="", "Bachelor's", L2)
```

---

## Step 4: Standardise Department Names

Use Find & Replace (**Ctrl + H**) in the Department column (Column C):

| Find                  | Replace With  |
|-----------------------|---------------|
| engineering           | Engineering   |
| Engg                  | Engineering   |
| ENGINEERING           | Engineering   |
| hr                    | HR            |
| H.R.                  | HR            |
| Human Resources       | HR            |
| finance               | Finance       |
| Fin                   | Finance       |
| FINANCE               | Finance       |
| sales                 | Sales         |
| SALES                 | Sales         |
| Sales Dept            | Sales         |

**Verify:**
```excel
=SUMPRODUCT((1/COUNTIF(C2:C511, C2:C511)))    → Unique departments (should be 8)
```

---

## Step 5: Standardise Text Fields

### 5a. Proper Case for Name Column
Add helper column:
```excel
=PROPER(B2)
```
Then copy → paste as values back to Column B.

### 5b. Trim Extra Spaces (all text columns)
```excel
=TRIM(B2)          → Name
=TRIM(C2)          → Department
=TRIM(D2)          → Job_Role
```
Apply TRIM to all text columns, then paste values back.

### 5c. Standardise Gender (M/F → Male/Female)
Find & Replace:
```
"M" → "Male"       (match entire cell only)
"F" → "Female"     (match entire cell only)
```

---

## Step 6: Format Date Column (Joining_Date)

1. Select Column I (Joining_Date)
2. Press **Ctrl + 1** → Format Cells → Date → Select **YYYY-MM-DD** format
3. If dates show as numbers: Custom format → type `YYYY-MM-DD`

**Verify:**
```excel
=ISNUMBER(I2)      → Should return TRUE for all date cells
=TEXT(I2,"YYYY")   → Extract year to verify range (should be 1998–2024)
```

---

## Step 7: Add Derived Columns

Add these columns to the right of the dataset:

### Hire_Year
```excel
=YEAR(I2)
```

### Experience_Band
```excel
=IF(H2<=3, "Junior (0-3)",
 IF(H2<=7, "Mid (4-7)",
 IF(H2<=12, "Senior (8-12)", "Expert (13+)")))
```

### Attrition_Flag (0/1)
```excel
=IF(K2="Yes", 1, 0)
```

### Salary_Band
```excel
=IF(G2<60000, "< $60K",
 IF(G2<90000, "$60K-$90K",
 IF(G2<120000, "$90K-$120K",
 IF(G2<150000, "$120K-$150K", "> $150K"))))
```

---

## Step 8: Create Pivot Tables for Quick Analysis

### Pivot Table 1: Employee Count by Department
1. Insert → PivotTable → New Sheet
2. Rows: Department | Values: Count of Employee_ID

### Pivot Table 2: Avg Salary by Department
1. Insert → PivotTable → New Sheet
2. Rows: Department | Values: Average of Salary
3. Format values as Currency

### Pivot Table 3: Attrition Rate by Department
1. Insert → PivotTable
2. Rows: Department | Values: Average of Attrition_Flag
3. Format as Percentage

### Pivot Table 4: Salary by Gender (Pay Gap)
1. Insert → PivotTable
2. Rows: Gender | Values: Average of Salary

---

## Step 9: Use VLOOKUP for Job Role Salary Benchmarks

Create a separate sheet called `Salary_Benchmarks` with market salary data:

| Job_Role              | Market_Avg |
|-----------------------|------------|
| Software Engineer     | 115000     |
| Data Engineer         | 120000     |
| Financial Analyst     | 85000      |
| ... (etc.)            | ...        |

Then in the main sheet, add column `Market_Avg`:
```excel
=IFERROR(VLOOKUP(D2, Salary_Benchmarks!$A:$B, 2, FALSE), "N/A")
```

And `Salary_vs_Market`:
```excel
=IF(R2="N/A", "N/A", IF(G2 >= R2, "At/Above Market", "Below Market"))
```

---

## Step 10: Final Data Validation Checks

Run these checks to confirm data quality:

```excel
// No duplicate Employee IDs
=SUMPRODUCT((COUNTIF(A2:A511,A2:A511)>1)*1)   → Should be 0

// All ages in valid range (22-60)
=COUNTIF(F:F,"<22")+COUNTIF(F:F,">60")         → Should be 0

// All Attrition values are Yes/No
=SUMPRODUCT((COUNTIF(K2:K511,{"Yes","No"})=0)*1) → Should be 0

// All salaries are positive
=COUNTIF(G:G,"<=0")                             → Should be 0

// All performance ratings 1-5
=COUNTIF(J:J,"<1")+COUNTIF(J:J,">5")           → Should be 0
```

---

## Summary: Excel Cleaning Checklist

| Step | Task                          | Status |
|------|-------------------------------|--------|
| 1    | Inspect data layout           | ☐      |
| 2    | Remove duplicates             | ☐      |
| 3a   | Identify blanks               | ☐      |
| 3b   | Fill missing Salary           | ☐      |
| 3c   | Fill missing Performance      | ☐      |
| 3d   | Fill missing Education        | ☐      |
| 4    | Standardise Department names  | ☐      |
| 5    | Proper case & trim whitespace | ☐      |
| 6    | Format Joining_Date           | ☐      |
| 7    | Add derived columns           | ☐      |
| 8    | Create Pivot Tables           | ☐      |
| 9    | VLOOKUP salary benchmarks     | ☐      |
| 10   | Final validation checks       | ☐      |

Save the cleaned file as: `HR_Dataset_Clean.xlsx`
