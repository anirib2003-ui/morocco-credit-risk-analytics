import os
import pandas as pd

RAW_DATA_PATH = os.path.join("data", "raw")

datasets = {
    "customers": "customers.csv",
    "loan_applications": "loan_applications.csv",
    "loans": "loans.csv",
    "repayments": "repayments.csv",
    "collections": "collections.csv"
}

print("=== بدء فحص ملفات مشروع Morocco Credit Risk Analytics ===\n")

for name, filename in datasets.items():
    file_path = os.path.join(RAW_DATA_PATH, filename)
    
    if not os.path.exists(file_path):
        print(f"[خطأ] الملف غير موجود: {file_path}")
        continue
        
    df = pd.read_csv(file_path)
    print(f"📌 الجدول: {name.upper()} ({filename})")
    print(f"   - الأبعاد (Rows, Columns): {df.shape}")
    print(f"   - الأعمدة: {list(df.columns)}")
    print(f"   - مجموع القيم الفارغة (Nulls): {df.isna().sum().sum()}")
    print("-" * 60)