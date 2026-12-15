USE MoroccoCreditRiskDB;
GO

-- 1. المؤشرات التنفيذية الشاملة لمحفظة القروض (Executive Portfolio KPIs)
SELECT 
    COUNT(DISTINCT customer_id) AS total_borrowers,
    COUNT(loan_id) AS total_loans,
    SUM(principal_amount_mad) AS total_loan_portfolio_mad,
    SUM(outstanding_balance_mad) AS total_outstanding_balance_mad,
    ROUND(AVG(principal_amount_mad), 2) AS avg_loan_amount_mad,
    ROUND(AVG(monthly_installment_mad), 2) AS avg_monthly_installment_mad,
    ROUND(AVG(CAST(default_status AS FLOAT)) * 100, 2) AS overall_default_rate_pct,
    ROUND(AVG(CASE WHEN days_past_due > 0 THEN 1.0 ELSE 0.0 END) * 100, 2) AS overdue_loans_pct
FROM vw_loan_portfolio_master;
GO

-- 2. مؤشرات أداء سداد الأقساط الشهرية (Repayment Performance KPIs)
SELECT 
    COUNT(*) AS total_installments,
    SUM(amount_due_mad) AS total_due_mad,
    SUM(amount_paid_mad) AS total_paid_mad,
    ROUND((SUM(amount_paid_mad) / SUM(amount_due_mad)) * 100, 2) AS collection_rate_pct,
    ROUND(AVG(CASE WHEN payment_status = 'On Time' THEN 1.0 ELSE 0.0 END) * 100, 2) AS on_time_payment_rate_pct
FROM repayments;
GO

-- 3. إنشاء View خاصة بالمؤشرات الرئيسية لتسهيل ربطها بـ Power BI
CREATE OR ALTER VIEW vw_kpi_executive_summary AS
SELECT 
    (SELECT COUNT(*) FROM customers) AS total_customers,
    COUNT(loan_id) AS total_loans,
    SUM(principal_amount_mad) AS total_loan_portfolio_mad,
    SUM(outstanding_balance_mad) AS total_outstanding_balance_mad,
    ROUND(AVG(principal_amount_mad), 2) AS avg_loan_amount_mad,
    ROUND(AVG(monthly_installment_mad), 2) AS avg_monthly_installment_mad,
    ROUND(AVG(CAST(default_status AS FLOAT)) * 100, 2) AS overall_default_rate_pct,
    ROUND(AVG(CASE WHEN days_past_due > 0 THEN 1.0 ELSE 0.0 END) * 100, 2) AS overdue_loans_pct
FROM vw_loan_portfolio_master;
GO