USE MoroccoCreditRiskDB;
GO

-- 1. التحقق من عدد الأسطر المستوردة في كل جدول (Row Count Verification)
SELECT 'customers' AS table_name, COUNT(*) AS total_rows FROM customers
UNION ALL
SELECT 'loan_applications', COUNT(*) FROM loan_applications
UNION ALL
SELECT 'loans', COUNT(*) FROM loans
UNION ALL
SELECT 'repayments', COUNT(*) FROM repayments
UNION ALL
SELECT 'collections', COUNT(*) FROM collections;
GO

-- 2. التحقق من عدم وجود قيم مالية سالبة أو غير منطقية
SELECT 
    SUM(CASE WHEN principal_amount_mad <= 0 THEN 1 ELSE 0 END) AS invalid_principal,
    SUM(CASE WHEN monthly_installment_mad <= 0 THEN 1 ELSE 0 END) AS invalid_installment,
    SUM(CASE WHEN debt_to_income_ratio < 0 OR debt_to_income_ratio > 1 THEN 1 ELSE 0 END) AS invalid_dti
FROM loans;
GO

-- 3. التحقق من التناسق المنطقي لحالة التعثر وتاريخ التعثر
SELECT 
    default_status,
    COUNT(*) AS total_loans,
    SUM(CASE WHEN default_date IS NULL THEN 1 ELSE 0 END) AS null_default_dates,
    SUM(CASE WHEN default_date IS NOT NULL THEN 1 ELSE 0 END) AS populated_default_dates
FROM loans
GROUP BY default_status;
GO