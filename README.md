# 🇲🇦 Morocco Credit Risk Analytics & Loan Default Prediction (Atlas Credit Maroc)

End-to-end **Data Analytics, Business Intelligence, and Machine Learning** project analyzing consumer lending risk across 12 Moroccan regions using **Python, SQL Server, and Power BI**.

## 📌 Business Problem & Key KPIs
* **Total Loan Portfolio:** 410.65M MAD (8,000 disbursed loans across 10,000 customers)
* **Outstanding Balance:** 313.12M MAD
* **Overall Default Rate:** 15.93% | **Overdue Loans:** 17.88%
* **Installment Collection Rate:** 95.25% (82.39% on-time payments)

## 🛠️ Tech Stack & Architecture
* **Python (`pandas`, `scikit-learn`, `sqlalchemy`, `pyodbc`):** Data cleaning, feature engineering, EDA, automated SQL ETL pipeline, and binary classification modeling.
* **SQL Server (`MoroccoCreditRiskDB`):** Relational schema (5 normalized tables), data quality auditing, KPI queries, and analytical views.
* **Power BI Desktop:** 4-page interactive dashboard (`Executive Overview`, `Risk & Customer Analysis`, `Repayment & Collections Monitoring`, `ML Risk & Predictions`).

## 🔍 Key Analytical & ML Findings
1. **High-Risk Segments:** *Debt Consolidation* loans show the highest default rate (**27.54%**), while borrowers with **Critical DTI (>45%)** experience a **~34%** default rate compared to **~12%** for Low DTI (<20%).
2. **Predictive Modeling:** Evaluated 4 leakage-free classifiers on stratified data; **Logistic Regression** achieved the best balance for risk detection (**ROC-AUC: 0.7751**, **Recall: 69.80%**), driven primarily by `debt_to_income_ratio`, `monthly_income_mad`, and `annual_interest_rate`.

## 💡 Strategic Recommendations
* **Enforce DTI Thresholds:** Cap automatic approvals at **45% DTI** and require additional guarantees for *Debt Consolidation* applicants.
* **Risk-Based Early Collections:** Use ML probability tiers (`High Risk >55%`) to trigger proactive SMS/phone follow-ups before accounts escalate to costly legal actions.
## 📊 Power BI Dashboard & ML Evaluation

### 1. Executive Overview
![Executive Overview](documentation/dashboard_screenshots/01_executive_overview.png)

### 2. Risk & Customer Analysis
![Risk & Customer Analysis](documentation/dashboard_screenshots/02_risk_customer_analysis.png)

### 3. Repayment & Collections Monitoring
![Repayment & Collections Monitoring](documentation/dashboard_screenshots/03_repayment_collections.png)

### 4. ML Risk & Predictions
![ML Risk & Predictions](documentation/dashboard_screenshots/04_ml_risk_predictions.png)

### 5. ROC Curves Comparison
![ROC Curves Comparison](machine_learning/evaluation/roc_curves_comparison.png)