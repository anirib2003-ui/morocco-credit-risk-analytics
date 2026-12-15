# 📘 Morocco Credit Risk Analytics — Complete Project Guide

## 1. ⚙️ Technical Execution Pipeline
1. **Data Cleaning & EDA (`scripts/01` ➔ `03`):** Audit raw CSVs (`data/raw/`), engineer risk segments (`income_group`, `dti_category`, `term_category`), and export cleaned datasets to `data/processed/`.
2. **Database & ETL (`sql/database_creation.sql` + `scripts/04_load_to_sqlserver.py`):** Build `MoroccoCreditRiskDB` in SQL Server (5 normalized tables) and automate ingestion via `SQLAlchemy`.
3. **KPIs & Views (`sql/kpi_queries.sql` & `business_analysis.sql`):** Validate data quality and create `vw_loan_portfolio_master` for centralized reporting.
4. **Machine Learning (`scripts/05_ml_credit_risk.py`):** Train 4 leakage-free classifiers, save the winning **Logistic Regression** model (`ROC-AUC: 0.7751`, `Recall: 69.80%`), and push risk scores to SQL Server.

---

## 2. 📊 Power BI Dashboard User Guide (`Morocco_Credit_Risk_Dashboard.pbix`)
* **Page 1 — Executive Overview:** Track high-level portfolio health (**410.65M MAD** disbursed, **313.12M MAD** outstanding, **15.93%** default rate) and filter dynamically by Moroccan `region` and `loan_purpose`.
* **Page 2 — Risk & Customer Analysis:** Identify vulnerable segments—borrowers with **Critical DTI (>45%)** reach a **~34%** default rate, while **Low Income (<5k MAD)** reaches **~37%**.
* **Page 3 — Repayment & Collections Monitoring:** Monitor installment collection efficiency (**95.25%**) and compare recovery rates across collection channels (**9.30M MAD** recovered).
* **Page 4 — ML Risk & Predictions:** Inspect model comparison metrics, top risk drivers (`debt_to_income_ratio`, `monthly_income_mad`, `annual_interest_rate`), and borrower distribution across `Low`, `Medium`, and `High` risk tiers.

---

## 3. 🎯 Interview Defense & Key Decisions
* **Preventing Target Leakage:** Excluded post-disbursement variables (`default_date`, `days_past_due`, `loan_status`) so the model predicts default strictly at application time.
* **Metric Selection:** Prioritized **Recall (69.80%)** and **ROC-AUC (0.7751)** over raw Accuracy because missing a defaulting borrower costs the bank significantly more than flagging a safe one.
* **Actionable Policy:** Recommended capping automated approvals at **45% DTI** and applying stricter underwriting on **Debt Consolidation** loans (**27.54%** default rate).