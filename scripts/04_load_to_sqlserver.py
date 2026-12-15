import os
import urllib
import pyodbc
import pandas as pd
from sqlalchemy import create_engine, text

PROCESSED_DIR = os.path.join("data", "processed")
SERVER = r".\SQLEXPRESS"
DATABASE = "MoroccoCreditRiskDB"

# 1. اختيار أحدث تعريف ODBC حديث بالأولوية
preferred_drivers = [
    "ODBC Driver 18 for SQL Server",
    "ODBC Driver 17 for SQL Server",
    "ODBC Driver 13 for SQL Server",
    "SQL Server Native Client 11.0",
]
installed_drivers = pyodbc.drivers()
print(f"[INFO] Installed ODBC Drivers: {installed_drivers}")

driver = next((d for d in preferred_drivers if d in installed_drivers), None)
if not driver:
    raise RuntimeError(f"Modern SQL Server ODBC Driver not found. Available: {installed_drivers}")

print(f"[INFO] Selected ODBC Driver: {driver}")

# 2. إعداد الاتصال بقاعدة البيانات
params = urllib.parse.quote_plus(
    f"DRIVER={{{driver}}};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    f"Trusted_Connection=yes;"
    f"TrustServerCertificate=yes;"
)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}", fast_executemany=True)

# 3. ترتيب التحميل من الجداول الأب إلى الجداول الابن
load_order = [
    ("customers", "customers_clean.csv"),
    ("loan_applications", "loan_applications_clean.csv"),
    ("loans", "loans_clean.csv"),
    ("repayments", "repayments_clean.csv"),
    ("collections", "collections_clean.csv"),
]

print("\n=== Starting Data Load into SQL Server ===\n")

with engine.begin() as conn:
    for table_name, csv_file in load_order:
        file_path = os.path.join(PROCESSED_DIR, csv_file)
        df = pd.read_csv(file_path)
        
        # تحويل القيم الفارغة (NaN) إلى None لتُقرأ كـ NULL في SQL Server
        df = df.astype(object).where(pd.notnull(df), None)
        
        df.to_sql(table_name, con=conn, if_exists="append", index=False, chunksize=2000)
        
        count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar()
        print(f"[LOADED] Table '{table_name}': {count:,} rows verified in SQL Server.")

print("\n[SUCCESS] All datasets integrated into MoroccoCreditRiskDB!")