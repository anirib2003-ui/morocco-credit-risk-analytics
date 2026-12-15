USE MoroccoCreditRiskDB;
GO

-- 1. تحليل التعثر حسب الغرض من القرض (Default Rate by Loan Purpose)
SELECT 
    loan_purpose,
    COUNT(*) AS total_loans,
    SUM(principal_amount_mad) AS portfolio_exposure_mad,
    ROUND(AVG(CAST(default_status AS FLOAT)) * 100, 2) AS default_rate_pct
FROM vw_loan_portfolio_master
GROUP BY loan_purpose
ORDER BY default_rate_pct DESC;
GO

-- 2. التركز الجغرافي للقروض والتعثر حسب الجهات المغربية (Regional Exposure & Risk)
SELECT 
    region,
    COUNT(*) AS total_loans,
    SUM(principal_amount_mad) AS total_exposure_mad,
    SUM(outstanding_balance_mad) AS outstanding_balance_mad,
    ROUND(AVG(CAST(default_status AS FLOAT)) * 100, 2) AS default_rate_pct
FROM vw_loan_portfolio_master
GROUP BY region
ORDER BY total_exposure_mad DESC;
GO

-- 3. تحليل المخاطر حسب فئة الدخل الشهري (Default Risk by Income Group)
SELECT 
    income_group,
    COUNT(*) AS total_loans,
    ROUND(AVG(monthly_income_mad), 2) AS avg_income_mad,
    ROUND(AVG(debt_to_income_ratio) * 100, 2) AS avg_dti_pct,
    ROUND(AVG(CAST(default_status AS FLOAT)) * 100, 2) AS default_rate_pct
FROM vw_loan_portfolio_master
GROUP BY income_group
ORDER BY default_rate_pct DESC;
GO

-- 4. العلاقة بين مدة القرض ومعدل التعثر (Loan Duration vs Default Rate)
SELECT 
    loan_term_months,
    term_category,
    COUNT(*) AS total_loans,
    ROUND(AVG(principal_amount_mad), 2) AS avg_principal_mad,
    ROUND(AVG(CAST(default_status AS FLOAT)) * 100, 2) AS default_rate_pct
FROM vw_loan_portfolio_master
GROUP BY loan_term_months, term_category
ORDER BY loan_term_months ASC;
GO

-- 5. View لتوزيع حالات الأداء الشهري (للاستعمال في Power BI)
CREATE OR ALTER VIEW vw_repayment_performance AS
SELECT 
    payment_status,
    COUNT(*) AS installment_count,
    SUM(amount_due_mad) AS total_due_mad,
    SUM(amount_paid_mad) AS total_paid_mad,
    ROUND(AVG(CAST(days_late AS FLOAT)), 1) AS avg_days_late
FROM repayments
GROUP BY payment_status;
GO