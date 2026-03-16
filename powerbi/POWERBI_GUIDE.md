# HR Analytics Dashboard — Power BI Guide
# =========================================
# File: powerbi/POWERBI_GUIDE.md
# This guide documents all DAX measures, KPIs, charts, slicers,
# and layout recommendations for the Power BI dashboard.

---

## 1. Data Source Connection

**File → Get Data → Text/CSV** → Select `data/HR_Dataset.csv`

Apply the following Power Query steps in the Advanced Editor:

```m
let
    Source           = Csv.Document(File.Contents("HR_Dataset.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]),
    Headers          = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    // Fix types
    TypedTable       = Table.TransformColumnTypes(Headers, {
        {"Employee_ID", type text}, {"Name", type text}, {"Department", type text},
        {"Job_Role", type text}, {"Gender", type text}, {"Age", Int64.Type},
        {"Salary", Currency.Type}, {"Experience_Years", Int64.Type},
        {"Joining_Date", type date}, {"Performance_Rating", Int64.Type},
        {"Attrition", type text}, {"Education_Level", type text}, {"Location", type text}
    }),
    // Standardise Department names
    FixedDepts       = Table.ReplaceValue(TypedTable, each [Department],
        each if Text.Lower([Department]) = "engg" or Text.Lower([Department]) = "engineering"
             then "Engineering"
        else if Text.Lower([Department]) = "h.r." or Text.Lower([Department]) = "human resources"
             then "HR"
        else if Text.Lower([Department]) = "fin" then "Finance"
        else if Text.Lower([Department]) = "sales dept" then "Sales"
        else [Department],
        Replacer.ReplaceValue, {"Department"}),
    // Remove duplicates
    NoDupes          = Table.Distinct(FixedDepts, {"Employee_ID"}),
    // Add Hire_Year column
    AddHireYear      = Table.AddColumn(NoDupes, "Hire_Year",
        each Date.Year([Joining_Date]), Int64.Type),
    // Add Experience Band
    AddExpBand       = Table.AddColumn(AddHireYear, "Experience_Band",
        each if [Experience_Years] <= 3 then "Junior (0-3)"
        else if [Experience_Years] <= 7 then "Mid (4-7)"
        else if [Experience_Years] <= 12 then "Senior (8-12)"
        else "Expert (13+)", type text),
    // Add Attrition Flag
    AddAttrFlag      = Table.AddColumn(AddExpBand, "Attrition_Flag",
        each if [Attrition] = "Yes" then 1 else 0, Int64.Type)
in
    AddAttrFlag
```

---

## 2. DAX Measures

Create a dedicated **Measures** table (blank table named `_Measures`).

```dax
// ── KPI Measures ──────────────────────────────────────────────────────────────

Total Employees =
COUNTROWS( HR_Employees )

Attrition Rate =
DIVIDE(
    CALCULATE( COUNTROWS(HR_Employees), HR_Employees[Attrition] = "Yes" ),
    COUNTROWS(HR_Employees),
    0
)

Attrition Rate % =
FORMAT( [Attrition Rate], "0.00%" )

Average Salary =
AVERAGEX( HR_Employees, HR_Employees[Salary] )

Average Experience =
AVERAGEX( HR_Employees, HR_Employees[Experience_Years] )

Average Performance =
AVERAGEX( HR_Employees, HR_Employees[Performance_Rating] )

// ── Department-Level Measures ─────────────────────────────────────────────────

Dept Attrition Count =
CALCULATE(
    COUNTROWS(HR_Employees),
    HR_Employees[Attrition] = "Yes"
)

Dept Employee Count =
CALCULATE( COUNTROWS(HR_Employees) )

Salary Variance =
VAR AvgSal = [Average Salary]
RETURN
    AVERAGEX(
        HR_Employees,
        ( HR_Employees[Salary] - AvgSal ) ^ 2
    )

Salary Std Dev =
SQRT( [Salary Variance] )

// ── Gender Pay Gap ────────────────────────────────────────────────────────────

Male Avg Salary =
CALCULATE( [Average Salary], HR_Employees[Gender] = "Male" )

Female Avg Salary =
CALCULATE( [Average Salary], HR_Employees[Gender] = "Female" )

Gender Pay Gap % =
FORMAT(
    DIVIDE( [Male Avg Salary] - [Female Avg Salary], [Male Avg Salary], 0 ),
    "0.00%"
)

// ── Period Comparisons (if Date table added) ──────────────────────────────────
// Requires a Date dimension table linked on Joining_Date

YoY Hire Growth =
VAR CurrentYearHires = CALCULATE( [Total Employees], YEAR(HR_Employees[Joining_Date]) = YEAR(TODAY()) - 1 )
VAR PreviousYearHires = CALCULATE( [Total Employees], YEAR(HR_Employees[Joining_Date]) = YEAR(TODAY()) - 2 )
RETURN
    DIVIDE( CurrentYearHires - PreviousYearHires, PreviousYearHires, BLANK() )
```

---

## 3. Report Pages & Layout

### Page 1 — Executive Overview
*Canvas size: 1280 × 720 px | Dark theme (#1e2130 background)*

| Position        | Visual                      | Fields Used                          |
|----------------|-----------------------------|--------------------------------------|
| Top-left row   | KPI Card — Total Employees  | [Total Employees]                    |
| Top-left row   | KPI Card — Attrition Rate   | [Attrition Rate %]                   |
| Top-left row   | KPI Card — Avg Salary       | [Average Salary]                     |
| Top-left row   | KPI Card — Avg Experience   | [Average Experience]                 |
| Centre-left    | Donut Chart — Gender Split  | Gender, Count                        |
| Centre         | Bar Chart — Emp by Dept     | Department, [Total Employees]        |
| Centre-right   | Line Chart — Hiring Trend   | Hire_Year, [Total Employees]         |
| Bottom         | Slicers (horizontal)        | Department, Gender, Job_Role, Experience_Band |

---

### Page 2 — Attrition Deep Dive

| Visual                           | Type              | Fields                                      |
|----------------------------------|-------------------|---------------------------------------------|
| Attrition Rate by Department     | Clustered Bar     | Department, [Attrition Rate %]              |
| Active vs. Left Employees        | Stacked Column    | Department, Attrition, Count                |
| Attrition by Experience Band     | Column Chart      | Experience_Band, [Attrition Rate %]         |
| High Performers Who Left         | Table             | Name, Dept, Salary, Performance_Rating, Attrition |
| Attrition by Gender              | Pie               | Gender, Attrition_Flag                      |

**Conditional Formatting**: Set bar colour rule — if Attrition Rate > 20% → Red, else Green.

---

### Page 3 — Salary & Compensation

| Visual                           | Type              | Fields                                      |
|----------------------------------|-------------------|---------------------------------------------|
| Salary Distribution              | Histogram         | Salary (bin size $10,000)                   |
| Avg Salary by Department         | Horizontal Bar   | Department, [Average Salary]                |
| Salary by Job Role (Top 10)      | Bar               | Job_Role, [Average Salary] (Top N filter)   |
| Gender Pay Gap                   | KPI / Card pair   | [Male Avg Salary], [Female Avg Salary]      |
| Salary vs. Performance           | Scatter           | Performance_Rating (X), Salary (Y), Dept    |
| Education Level vs. Salary       | Column            | Education_Level, [Average Salary]           |

---

### Page 4 — Department Performance

| Visual                           | Type              | Fields                                      |
|----------------------------------|-------------------|---------------------------------------------|
| Avg Performance Rating by Dept   | Column            | Department, [Average Performance]           |
| Performance Distribution         | Stacked Bar       | Department, Performance_Rating              |
| Dept Summary Table               | Matrix            | Department + KPIs (Headcount, Attrition %, Avg Salary, Avg Exp) |
| Experience Band by Department    | 100% Stacked Bar  | Department, Experience_Band                 |

---

## 4. Slicers Configuration

| Slicer         | Type           | Field             | Default    |
|----------------|----------------|-------------------|------------|
| Department     | Dropdown       | Department        | All        |
| Gender         | Tile (button)  | Gender            | All        |
| Job Role       | Dropdown       | Job_Role          | All        |
| Experience     | Tile (button)  | Experience_Band   | All        |
| Hire Year      | Range Slider   | Hire_Year         | All years  |

Enable **Sync Slicers** across all pages via View → Sync Slicers.

---

## 5. Formatting Tips

- **Theme**: Import `powerbi/HR_Theme.json` (included below)
- **Font**: Segoe UI throughout
- **KPI Cards**: Enable Data Label, set font size 28, bold
- **Conditional Formatting** on Attrition Rate column: Red > 25%, Yellow 15-25%, Green < 15%
- **Tooltips**: Add custom tooltips showing Avg Salary + Attrition Rate on hover for bar charts

---

## 6. Power BI Theme JSON

Save as `powerbi/HR_Theme.json`, then **View → Themes → Browse → HR_Theme.json**:

```json
{
  "name": "HR Analytics Theme",
  "dataColors": [
    "#264653", "#2a9d8f", "#e9c46a", "#f4a261",
    "#e76f51", "#457b9d", "#a8dadc", "#e63946"
  ],
  "background": "#ffffff",
  "foreground": "#1e2130",
  "tableAccent": "#2a9d8f",
  "visualStyles": {
    "*": {
      "*": {
        "fontFamily": [{ "value": "Segoe UI" }]
      }
    },
    "card": {
      "*": {
        "calloutValue": [{ "fontSize": 28, "bold": true }],
        "border": [{ "show": true, "color": { "solid": { "color": "#2a9d8f" } } }],
        "background": [{ "show": true, "color": { "solid": { "color": "#f0fafa" } } }]
      }
    }
  }
}
```
