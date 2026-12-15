import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# إعداد التصميم العام للمبيانات
sns.set_theme(style="whitegrid", palette="muted")
PROCESSED_DIR = os.path.join("data", "processed")
CHARTS_DIR = os.path.join("documentation", "eda_charts")
os.makedirs(CHARTS_DIR, exist_ok=True)

print("=== PHASE 02: Exploratory Data Analysis (EDA) ===\n")

# 1. تحميل البيانات المنظفة
customers = pd.read_csv(os.path.join(PROCESSED_DIR, "customers_clean.csv"))
applications = pd.read_csv(os.path.join(PROCESSED_DIR, "loan_applications_clean.csv"))
loans = pd.read_csv(os.path.join(PROCESSED_DIR, "loans_clean.csv"))
repayments = pd.read_csv(os.path.join(PROCESSED_DIR, "repayments_clean.csv"))

# 2. دمج الجداول للحصول على نظرة شاملة لكل قرض
df_loans = (
    loans.merge(customers, on="customer_id", how="left")
         .merge(applications[["application_id", "loan_purpose"]], on="application_id", how="left")
)

# 3. طباعة الملخص الإحصائي الرئيسي
print(f"Total Customers: {len(customers):,}")
print(f"Total Applications: {len(applications):,} (Approval Rate: {(applications['application_status']=='Approved').mean()*100:.2f}%)")
print(f"Total Active/Historical Loans: {len(loans):,}")
print(f"Overall Default Rate: {loans['default_status'].mean()*100:.2f}%")
print(f"Average Loan Amount: {loans['principal_amount_mad'].mean():,.2f} MAD")
print(f"Average Monthly Income: {customers['monthly_income_mad'].mean():,.2f} MAD\n")

# 4. المبيان 1: توزيع الدخل الشهري ومبالغ القروض
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sns.histplot(customers["monthly_income_mad"], bins=40, kde=True, color="#1f77b4", ax=axes[0])
axes[0].set_title("Monthly Income Distribution (MAD)")
axes[0].set_xlabel("Monthly Income (MAD)")

sns.histplot(loans["principal_amount_mad"], bins=35, kde=True, color="#2ca02c", ax=axes[1])
axes[1].set_title("Loan Principal Amount Distribution (MAD)")
axes[1].set_xlabel("Principal Amount (MAD)")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "01_income_and_loan_distributions.png"), dpi=300)
plt.close()

# 5. المبيان 2: معدل التعثر حسب الغرض من القرض (Loan Purpose)
purpose_default = df_loans.groupby("loan_purpose")["default_status"].mean().sort_values(ascending=False) * 100
plt.figure(figsize=(10, 5))
sns.barplot(x=purpose_default.values, y=purpose_default.index, hue=purpose_default.index, palette="Reds_r", legend=False)
plt.title("Default Rate (%) by Loan Purpose")
plt.xlabel("Default Rate (%)")
plt.ylabel("Loan Purpose")
for idx, val in enumerate(purpose_default.values):
    plt.text(val + 0.4, idx, f"{val:.1f}%", va="center")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "02_default_rate_by_purpose.png"), dpi=300)
plt.close()

# 6. المبيان 3: معدل التعثر حسب فئة الدخل وفئة المديونية (DTI)
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
income_order = ["Low (<5k MAD)", "Lower-Middle (5k-10k)", "Upper-Middle (10k-18k)", "High (>18k MAD)"]
inc_def = df_loans.groupby("income_group", observed=False)["default_status"].mean().reindex(income_order) * 100
sns.barplot(x=inc_def.index, y=inc_def.values, hue=inc_def.index, palette="Blues_r", legend=False, ax=axes[0])
axes[0].set_title("Default Rate (%) by Income Group")
axes[0].set_ylabel("Default Rate (%)")
axes[0].tick_params(axis="x", rotation=15)

dti_order = ["Low (<20%)", "Moderate (20%-35%)", "High (35%-45%)", "Critical (>45%)"]
dti_def = df_loans.groupby("dti_category", observed=False)["default_status"].mean().reindex(dti_order) * 100
sns.barplot(x=dti_def.index, y=dti_def.values, hue=dti_def.index, palette="Oranges", legend=False, ax=axes[1])
axes[1].set_title("Default Rate (%) by Debt-to-Income (DTI)")
axes[1].set_ylabel("Default Rate (%)")
axes[1].tick_params(axis="x", rotation=15)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "03_default_by_income_and_dti.png"), dpi=300)
plt.close()

# 7. المبيان 4: التوزيع الجغرافي للقروض ومعدل التعثر حسب الجهات المغربية
reg_stats = df_loans.groupby("region").agg(total_loans=("loan_id", "count"), default_rate=("default_status", "mean")).sort_values("total_loans", ascending=False)
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
sns.barplot(x=reg_stats["total_loans"], y=reg_stats.index, hue=reg_stats.index, palette="viridis", legend=False, ax=axes[0])
axes[0].set_title("Number of Loans by Moroccan Region")
axes[0].set_xlabel("Total Loans")

reg_def_sorted = reg_stats.sort_values("default_rate", ascending=False)
sns.barplot(x=reg_def_sorted["default_rate"]*100, y=reg_def_sorted.index, hue=reg_def_sorted.index, palette="magma", legend=False, ax=axes[1])
axes[1].set_title("Default Rate (%) by Moroccan Region")
axes[1].set_xlabel("Default Rate (%)")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "04_geographic_risk_analysis.png"), dpi=300)
plt.close()

# 8. المبيان 5: سلوك الأداء الشهري (Repayment Behavior)
pay_counts = repayments["payment_status"].value_counts()
plt.figure(figsize=(8, 5))
sns.barplot(x=pay_counts.index, y=pay_counts.values, hue=pay_counts.index, palette="Set2", legend=False)
plt.title("Repayment Behavior Breakdown (80,755 Installments)")
plt.ylabel("Number of Installments")
for idx, val in enumerate(pay_counts.values):
    plt.text(idx, val + 800, f"{val:,}", ha="center")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS_DIR, "05_repayment_behavior.png"), dpi=300)
plt.close()

print(f"[SUCCESS] 5 high-resolution EDA charts saved in '{CHARTS_DIR}'!")