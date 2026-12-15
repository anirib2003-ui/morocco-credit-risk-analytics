import os
import urllib
import joblib
import pyodbc
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.utils.class_weight import compute_sample_weight
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix, roc_curve
)

PROCESSED_DIR = os.path.join("data", "processed")
MODELS_DIR = os.path.join("machine_learning", "models")
EVAL_DIR = os.path.join("machine_learning", "evaluation")
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(EVAL_DIR, exist_ok=True)

print("=== PHASE 05: Credit Risk Machine Learning Pipeline ===\n")

# 1. تحميل البيانات ودمج المتغيرات المسموحة فقط (منع Target Leakage)
customers = pd.read_csv(os.path.join(PROCESSED_DIR, "customers_clean.csv"))
applications = pd.read_csv(os.path.join(PROCESSED_DIR, "loan_applications_clean.csv"))
loans = pd.read_csv(os.path.join(PROCESSED_DIR, "loans_clean.csv"))

df = (
    loans.merge(customers, on="customer_id", how="left")
         .merge(applications[["application_id", "loan_purpose", "existing_debt_mad",
                              "credit_history_length_months", "previous_defaults"]],
                on="application_id", how="left")
)

feature_cols = [
    "age", "gender", "region", "education_level", "marital_status",
    "employment_status", "employment_years", "monthly_income_mad",
    "household_size", "home_ownership", "years_at_current_address",
    "loan_purpose", "existing_debt_mad", "credit_history_length_months",
    "previous_defaults", "principal_amount_mad", "loan_term_months",
    "annual_interest_rate", "monthly_installment_mad", "debt_to_income_ratio"
]

X = df[feature_cols]
y = df["default_status"]

# 2. تقسيم البيانات (80% تدريب / 20% اختبار) مع الحفاظ على نسبة التعثر (Stratified)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

# 3. تجهيز المعالجة المسبقة (Scaling للأرقام + OneHotEncoding للنصوص)
num_cols = X.select_dtypes(include=["int64", "float64"]).columns.tolist()
cat_cols = X.select_dtypes(include=["object"]).columns.tolist()

preprocessor = ColumnTransformer([
    ("num", StandardScaler(), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols)
])

# 4. تعريف النماذج الأربعة مع معالجة عدم توازن الفئات (Imbalanced Data)
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
    "Decision Tree": DecisionTreeClassifier(max_depth=6, class_weight="balanced", random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=200, max_depth=8, class_weight="balanced", random_state=42),
    "Gradient Boosting": GradientBoostingClassifier(n_estimators=150, learning_rate=0.05, max_depth=4, random_state=42)
}

results = []
trained_pipelines = {}
plt.figure(figsize=(8, 6))

for name, clf in models.items():
    pipe = Pipeline([("prep", preprocessor), ("clf", clf)])
    
    if name == "Gradient Boosting":
        sw = compute_sample_weight(class_weight="balanced", y=y_train)
        pipe.fit(X_train, y_train, clf__sample_weight=sw)
    else:
        pipe.fit(X_train, y_train)
        
    y_pred = pipe.predict(X_test)
    y_prob = pipe.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)
    
    results.append({
        "model_name": name,
        "accuracy": round(acc, 4),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1_score": round(f1, 4),
        "roc_auc": round(auc, 4)
    })
    trained_pipelines[name] = pipe
    
    fpr, tpr, _ = roc_curve(y_test, y_prob)
    plt.plot(fpr, tpr, label=f"{name} (AUC = {auc:.3f})")

# حفظ منحنى ROC
plt.plot([0, 1], [0, 1], "k--", label="Random Guess (0.500)")
plt.title("ROC Curves Comparison - Credit Default Prediction")
plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate (Recall)")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig(os.path.join(EVAL_DIR, "roc_curves_comparison.png"), dpi=300)
plt.close()

results_df = pd.DataFrame(results).sort_values(by="roc_auc", ascending=False)
print("=== Model Comparison Results (Test Set: 1,600 Loans) ===")
print(results_df.to_string(index=False))

# 5. اختيار أفضل نموذج بناءً على ROC-AUC وحفظه
best_model_name = results_df.iloc[0]["model_name"]
best_pipe = trained_pipelines[best_model_name]
joblib.dump(best_pipe, os.path.join(MODELS_DIR, "best_credit_risk_model.joblib"))
print(f"\n[SAVED] Best Model ({best_model_name}) saved to '{MODELS_DIR}'")

# 6. استخراج Confusion Matrix وأهمية المتغيرات (Feature Importance)
y_best_pred = best_pipe.predict(X_test)
cm = confusion_matrix(y_test, y_best_pred)
cm_df = pd.DataFrame([
    {"actual": "Non-Default (0)", "predicted": "Non-Default (0)", "count": int(cm[0, 0])},
    {"actual": "Non-Default (0)", "predicted": "Default (1)", "count": int(cm[0, 1])},
    {"actual": "Default (1)", "predicted": "Non-Default (0)", "count": int(cm[1, 0])},
    {"actual": "Default (1)", "predicted": "Default (1)", "count": int(cm[1, 1])},
])

# استخراج Feature Importance من Random Forest لتفسير العوامل المؤثرة
rf_pipe = trained_pipelines["Random Forest"]
feature_names = rf_pipe.named_steps["prep"].get_feature_names_out()
importances = rf_pipe.named_steps["clf"].feature_importances_
fi_df = (
    pd.DataFrame({"feature": feature_names, "importance": importances})
      .sort_values("importance", ascending=False)
      .head(15)
)
fi_df["feature"] = fi_df["feature"].str.replace("num__", "").str.replace("cat__", "")

# 7. حساب احتمالية التعثر (Default Probability) لجميع القروض للعرض في Power BI
all_probs = best_pipe.predict_proba(X)[:, 1]
predictions_df = pd.DataFrame({
    "loan_id": df["loan_id"],
    "actual_default": df["default_status"],
    "predicted_probability": np.round(all_probs, 4),
    "predicted_default": best_pipe.predict(X),
    "risk_tier": pd.cut(
        all_probs,
        bins=[-0.01, 0.30, 0.55, 1.01],
        labels=["Low Risk (<30%)", "Medium Risk (30%-55%)", "High Risk (>55%)"]
    ).astype(str)
})

# حفظ جميع مخرجات التقييم محلياً
results_df.to_csv(os.path.join(EVAL_DIR, "ml_model_comparison.csv"), index=False)
cm_df.to_csv(os.path.join(EVAL_DIR, "ml_confusion_matrix.csv"), index=False)
fi_df.to_csv(os.path.join(EVAL_DIR, "ml_feature_importance.csv"), index=False)
predictions_df.to_csv(os.path.join(EVAL_DIR, "ml_loan_predictions.csv"), index=False)

# 8. رفع جداول التقييم إلى SQL Server لتغذية الصفحة 4 في Power BI
preferred_drivers = ["ODBC Driver 18 for SQL Server", "ODBC Driver 17 for SQL Server"]
driver = next((d for d in preferred_drivers if d in pyodbc.drivers()), None)
if driver:
    params = urllib.parse.quote_plus(
        f"DRIVER={{{driver}}};SERVER=.\\SQLEXPRESS;DATABASE=MoroccoCreditRiskDB;"
        f"Trusted_Connection=yes;TrustServerCertificate=yes;"
    )
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}", fast_executemany=True)
    with engine.begin() as conn:
        results_df.to_sql("ml_model_comparison", con=conn, if_exists="replace", index=False)
        cm_df.to_sql("ml_confusion_matrix", con=conn, if_exists="replace", index=False)
        fi_df.to_sql("ml_feature_importance", con=conn, if_exists="replace", index=False)
        predictions_df.to_sql("ml_loan_predictions", con=conn, if_exists="replace", index=False, chunksize=2000)
    print("[SUCCESS] ML evaluation tables uploaded to SQL Server (MoroccoCreditRiskDB)!")