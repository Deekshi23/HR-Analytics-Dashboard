# HR Analytics Dashboard - Strategic Workforce Intelligence

![Dashboard Overview](assets/screenshots/overview.png)

## 🌟 Executive Summary
A comprehensive, end-to-end HR Analytics solution designed for senior leadership to monitor workforce health, performance trends, and attrition risks. This project integrates multiple data streams into a unified, interactive intelligence platform.

## 📊 Key Analytical Dimensions
- **Workforce Composition**: Real-time tracking of headcount, gender diversity, and job-level distribution.
- **Attrition Intelligence**: Predictive insights into turnover rates and contributing factors like salary and tenure.
- **Performance vs. Satisfaction**: A correlation matrix mapping employee sentiment against manager-rated performance.
- **Investment Impact**: Analysis of training opportunities and their ROI on employee growth.

## 🚀 Technical Architecture
The pipeline follows a modern data engineering workflow:
1. **Data Engineering (Python/Pandas)**: Automated ETL pipeline integrating 5+ disparate datasets with advanced feature engineering.
2. **SQL Intelligence (SQLite)**: Structured relational database for complex analytical queries and longitudinal reporting.
3. **Advanced EDA (Seaborn/Matplotlib)**: Statistical analysis and premium visualization generation for deep-dive reports.
4. **Interactive Dashboard (Vite/Chart.js)**: A high-performance, glassmorphic web interface with real-time filtering and responsive KPIs.

## 🖼️ Visual Insights
### Analytics Deep-Dive
![Analytics](assets/screenshots/analytics.png)
*Visualizing headcount trends and gender diversity splits across the organization.*

### Filtered Workforce Views
![Filters](assets/screenshots/filters.png)
*Granular department-level drill-downs for targeted leadership decision-making.*

## 🛠️ Getting Started
1. **Run the Pipeline**: Execute `python run_pipeline.py` to trigger the full ETL and analytics engine.
2. **Launch Dashboard**:
   ```bash
   cd web-dashboard
   npm install
   npm run dev
   ```
3. **View SQL Reports**: Access pre-generated insights in the `outputs/` directory.

---
**Developed with precision for Senior HR Leadership.**
