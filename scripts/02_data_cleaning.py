import os
import pandas as pd
import numpy as np

RAW_DIR = os.path.join("data", "raw")
PROCESSED_DIR = os.path.join("data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)

print("=== PHASE 02: Starting Data Cleaning & Quality Audit ===\n")

# 1. Load datasets
customers = pd.read_csv(os.path.join(RAW_DIR, "customers.csv"))
applications = pd.read_csv(os.path.join(RAW_DIR, "loan_applications.csv"))
loans = pd.read_csv(os.path.join(RAW_DIR, "loans.csv"))
repayments = pd.read_csv(os.path.join(RAW_DIR, "repayments.csv"))
collections = pd.read_csv(os.path.join(RAW_DIR, "collections.csv"))

tables = {
    "customers": (customers, "customer_id"),
    "loan_applications": (applications, "application_id"),
    "loans": (loans, "loan_id"),
    "repayments": (repayments, "repayment_id"),
    "collections": (collections, "collection_id"),
}

# 2. Check & remove exact primary key duplicates if any
for name, (df, pk) in tables.items():
    dups = df.duplicated(subset=[pk]).sum()
    print(f"[AUDIT] {name}: {len(df)} rows | Duplicate {pk}: {dups}")
    if dups > 0:
        df.drop_duplicates(subset=[pk], keep="first", inplace=True)

# 3. Validate Foreign Key integrity
assert applications["customer_id"].isin(customers["customer_id"]).all(), "Broken FK: applications -> customers"
assert loans["application_id"].isin(applications["application_id"]).all(), "Broken FK: loans -> applications"
assert loans["customer_id"].isin(customers["customer_id"]).all(), "Broken FK: loans -> customers"
assert repayments["loan_id"].isin(loans["loan_id"]).all(), "Broken FK: repayments -> loans"
assert collections["loan_id"].isin(loans["loan_id"]).all(), "Broken FK: collections -> loans"
print("[AUDIT] All Foreign Key relationships verified successfully!")

# 4. Standardize text columns (strip extra spaces)
for df in [customers, applications, loans, repayments, collections]:
    str_cols = df.select_dtypes(include="object").columns
    for col in str_cols:
        df[col] = df[col].str.strip()

# 5. Parse date columns properly
applications["application_date"] = pd.to_datetime(applications["application_date"])
loans["disbursement_date"] = pd.to_datetime(loans["disbursement_date"])
loans["default_date"] = pd.to_datetime(loans["default_date"])  # Keeps NaT/Null for non-defaults
repayments["due_date"] = pd.to_datetime(repayments["due_date"])
repayments["payment_date"] = pd.to_datetime(repayments["payment_date"])  # Keeps NaT/Null for missed
collections["collection_date"] = pd.to_datetime(collections["collection_date"])

# 6. Feature Engineering: Create analytical segments for EDA & BI
# Income groups in MAD
income_bins = [0, 5000, 10000, 18000, np.inf]
income_labels = ["Low (<5k MAD)", "Lower-Middle (5k-10k)", "Upper-Middle (10k-18k)", "High (>18k MAD)"]
customers["income_group"] = pd.cut(customers["monthly_income_mad"], bins=income_bins, labels=income_labels)

# DTI risk buckets
dti_bins = [0, 0.20, 0.35, 0.45, np.inf]
dti_labels = ["Low (<20%)", "Moderate (20%-35%)", "High (35%-45%)", "Critical (>45%)"]
loans["dti_category"] = pd.cut(loans["debt_to_income_ratio"], bins=dti_bins, labels=dti_labels)

# Loan term category
loans["term_category"] = np.where(loans["loan_term_months"] <= 24, "Short-Term (<=24m)",
                         np.where(loans["loan_term_months"] <= 48, "Medium-Term (25-48m)", "Long-Term (>48m)"))

# 7. Export cleaned datasets to data/processed/
customers.to_csv(os.path.join(PROCESSED_DIR, "customers_clean.csv"), index=False)
applications.to_csv(os.path.join(PROCESSED_DIR, "loan_applications_clean.csv"), index=False)
loans.to_csv(os.path.join(PROCESSED_DIR, "loans_clean.csv"), index=False)
repayments.to_csv(os.path.join(PROCESSED_DIR, "repayments_clean.csv"), index=False)
collections.to_csv(os.path.join(PROCESSED_DIR, "collections_clean.csv"), index=False)

print("\n[SUCCESS] Cleaned datasets saved to 'data/processed/'!")