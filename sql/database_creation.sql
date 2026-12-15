-- 1. إنشاء قاعدة البيانات الخاصة بالمشروع
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = N'MoroccoCreditRiskDB')
BEGIN
    CREATE DATABASE MoroccoCreditRiskDB;
END
GO

USE MoroccoCreditRiskDB;
GO

-- 2. جدول الزبناء (Customers)
CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    age INT NOT NULL,
    gender VARCHAR(20) NOT NULL,
    city NVARCHAR(50) NOT NULL,
    region NVARCHAR(60) NOT NULL, -- NVARCHAR لدعم الحروف الفرنسية بحال é و â
    education_level VARCHAR(30) NOT NULL,
    marital_status VARCHAR(20) NOT NULL,
    employment_status VARCHAR(30) NOT NULL,
    employment_years DECIMAL(5, 2) NOT NULL,
    monthly_income_mad DECIMAL(12, 2) NOT NULL,
    household_size INT NOT NULL,
    home_ownership VARCHAR(20) NOT NULL,
    years_at_current_address DECIMAL(5, 2) NOT NULL,
    income_group VARCHAR(30) NOT NULL
);
GO

-- 3. جدول طلبات القروض (Loan Applications)
CREATE TABLE loan_applications (
    application_id VARCHAR(20) PRIMARY KEY,
    customer_id VARCHAR(20) NOT NULL,
    application_date DATE NOT NULL,
    loan_purpose VARCHAR(40) NOT NULL,
    requested_amount_mad DECIMAL(12, 2) NOT NULL,
    loan_term_months INT NOT NULL,
    annual_interest_rate DECIMAL(5, 2) NOT NULL,
    monthly_income_mad DECIMAL(12, 2) NOT NULL,
    existing_debt_mad DECIMAL(12, 2) NOT NULL,
    credit_history_length_months INT NOT NULL,
    previous_defaults INT NOT NULL,
    application_status VARCHAR(20) NOT NULL,
    CONSTRAINT FK_Applications_Customers FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
GO

-- 4. جدول القروض الممنوحة (Loans)
CREATE TABLE loans (
    loan_id VARCHAR(20) PRIMARY KEY,
    application_id VARCHAR(20) NOT NULL UNIQUE,
    customer_id VARCHAR(20) NOT NULL,
    disbursement_date DATE NOT NULL,
    principal_amount_mad DECIMAL(12, 2) NOT NULL,
    loan_term_months INT NOT NULL,
    annual_interest_rate DECIMAL(5, 2) NOT NULL,
    monthly_installment_mad DECIMAL(12, 2) NOT NULL,
    outstanding_balance_mad DECIMAL(12, 2) NOT NULL,
    loan_status VARCHAR(20) NOT NULL,
    default_status TINYINT NOT NULL,
    default_date DATE NULL, -- يقبل NULL للقروض السليمة
    days_past_due INT NOT NULL,
    debt_to_income_ratio DECIMAL(6, 4) NOT NULL,
    dti_category VARCHAR(30) NOT NULL,
    term_category VARCHAR(30) NOT NULL,
    CONSTRAINT FK_Loans_Applications FOREIGN KEY (application_id) REFERENCES loan_applications(application_id),
    CONSTRAINT FK_Loans_Customers FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
GO

-- 5. جدول الأقساط الشهرية (Repayments)
CREATE TABLE repayments (
    repayment_id VARCHAR(20) PRIMARY KEY,
    loan_id VARCHAR(20) NOT NULL,
    due_date DATE NOT NULL,
    payment_date DATE NULL, -- يقبل NULL للأقساط غير المؤداة (Missed)
    amount_due_mad DECIMAL(12, 2) NOT NULL,
    amount_paid_mad DECIMAL(12, 2) NOT NULL,
    payment_status VARCHAR(20) NOT NULL,
    days_late INT NOT NULL,
    CONSTRAINT FK_Repayments_Loans FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
);
GO

-- 6. جدول التحصيل (Collections)
CREATE TABLE collections (
    collection_id VARCHAR(20) PRIMARY KEY,
    loan_id VARCHAR(20) NOT NULL,
    collection_date DATE NOT NULL,
    collection_method VARCHAR(40) NOT NULL,
    collection_status VARCHAR(30) NOT NULL,
    recovered_amount_mad DECIMAL(12, 2) NOT NULL,
    remaining_debt_mad DECIMAL(12, 2) NOT NULL,
    CONSTRAINT FK_Collections_Loans FOREIGN KEY (loan_id) REFERENCES loans(loan_id)
);
GO
USE MoroccoCreditRiskDB;
GO

-- إنشاء View شاملة تجمع القروض ببيانات الزبناء وطلبات القروض
CREATE OR ALTER VIEW vw_loan_portfolio_master AS
SELECT 
    l.loan_id,
    l.application_id,
    l.customer_id,
    c.age,
    c.gender,
    c.city,
    c.region,
    c.education_level,
    c.employment_status,
    c.monthly_income_mad,
    c.income_group,
    a.application_date,
    a.loan_purpose,
    a.credit_history_length_months,
    a.previous_defaults,
    l.disbursement_date,
    l.principal_amount_mad,
    l.loan_term_months,
    l.term_category,
    l.annual_interest_rate,
    l.monthly_installment_mad,
    l.outstanding_balance_mad,
    l.loan_status,
    l.default_status,
    l.default_date,
    l.days_past_due,
    l.debt_to_income_ratio,
    l.dti_category
FROM loans l
INNER JOIN customers c ON l.customer_id = c.customer_id
INNER JOIN loan_applications a ON l.application_id = a.application_id;
GO

-- اختبار الـ View
SELECT TOP 10 * FROM vw_loan_portfolio_master;
GO