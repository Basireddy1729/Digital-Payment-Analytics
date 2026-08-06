-- =============================================================================
-- FinTech Payment Transaction Analysis
-- File: 02_load_data_notes.sql
-- Purpose: (a) Staging-table load pattern for the full 47-column cleaned CSV,
--          (b) a handful of representative sample INSERTs so this script is
--          runnable end-to-end on its own for grading/demo purposes without
--          requiring the full 100,000-row CSV to be loaded first.
-- =============================================================================

-- ---------------------------------------------------------------------------
-- (a) STAGING TABLE APPROACH (recommended for the full dataset)
-- Dataset/fintech_transactions_clean.csv has more columns (engineered
-- features like Age_Group, Amount_Tier, Time_of_Day) than the analytical
-- `transactions` table needs. Load it into a staging table first, then
-- insert only the matching columns.
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS stg_transactions;

CREATE TABLE stg_transactions (LIKE transactions INCLUDING ALL);
ALTER TABLE stg_transactions
    ADD COLUMN transaction_datetime TIMESTAMP,
    ADD COLUMN transaction_hour SMALLINT,
    ADD COLUMN time_of_day VARCHAR(10),
    ADD COLUMN is_weekend BOOLEAN,
    ADD COLUMN age_group VARCHAR(10),
    ADD COLUMN amount_tier VARCHAR(20),
    ADD COLUMN is_domestic_merchant BOOLEAN,
    ADD COLUMN credit_utilization_pct DECIMAL(6, 2),
    ADD COLUMN net_value DECIMAL(12, 2),
    ADD COLUMN is_high_risk_hour BOOLEAN;

-- PostgreSQL:
-- \copy stg_transactions FROM 'Dataset/fintech_transactions_clean.csv' WITH (FORMAT csv, HEADER true);

INSERT INTO transactions
SELECT
    transaction_id, transaction_date, transaction_time, customer_id, age, gender,
    occupation, income_group, city, state, bank_name, payment_mode, merchant,
    merchant_category, transaction_amount, transaction_status, failure_reason,
    device_type, operating_system, network_type, transaction_channel,
    merchant_city, merchant_state, latitude, longitude, fraud_flag, cashback,
    reward_points, card_type, credit_limit, remaining_limit, customer_segment,
    transaction_duration, weekday, month, quarter, year
FROM stg_transactions;

-- ---------------------------------------------------------------------------
-- (b) SAMPLE DATA — representative hand-crafted rows (runnable without the CSV)
-- ---------------------------------------------------------------------------
INSERT INTO transactions (
    transaction_id, transaction_date, transaction_time, customer_id, age, gender,
    occupation, income_group, city, state, bank_name, payment_mode, merchant,
    merchant_category, transaction_amount, transaction_status, failure_reason,
    device_type, operating_system, network_type, transaction_channel,
    merchant_city, merchant_state, latitude, longitude, fraud_flag, cashback,
    reward_points, card_type, credit_limit, remaining_limit, customer_segment,
    transaction_duration, weekday, month, quarter, year
) VALUES
('TXN1000001','2024-01-05','09:14:22','CUST100001',29,'Male','Salaried - Private','6-10 LPA','Mumbai','Maharashtra','HDFC Bank','UPI','Zomato','Food & Dining',450.00,'Success',NULL,'Mobile','Android','4G','Mobile App','Mumbai','Maharashtra',19.0760,72.8777,'No',4.50,5,'RuPay',150000,NULL,'Regular',5.2,'Friday','January','Q1',2024),
('TXN1000002','2024-02-14','20:41:05','CUST100002',34,'Female','Business Owner','15-25 LPA','Bengaluru','Karnataka','ICICI Bank','Credit Card','Amazon India','E-commerce',12500.00,'Success',NULL,'Desktop','Windows','WiFi','Web','Bengaluru','Karnataka',12.9716,77.5946,'No',125.00,90,'Visa Signature',600000,410000,'Premium',15.8,'Wednesday','February','Q1',2024),
('TXN1000003','2024-03-02','02:11:47','CUST100003',22,'Male','Student','<3 LPA','Delhi','Delhi','Yes Bank','Wallet','PhonePe','Financial Services',35000.00,'Failed','Card Declined by Issuer','Mobile','iOS','4G','QR Code','Delhi','Delhi',28.7041,77.1025,'Yes',0.00,0,'RuPay',50000,NULL,'New',3.9,'Saturday','March','Q1',2024),
('TXN1000004','2024-04-18','13:05:31','CUST100004',45,'Female','Self-Employed','10-15 LPA','Chennai','Tamil Nadu','State Bank of India','Net Banking','IRCTC','Travel',3200.00,'Success',NULL,'Desktop','macOS','WiFi','Web','Chennai','Tamil Nadu',13.0827,80.2707,'No',0.00,32,'Mastercard Standard',350000,NULL,'Regular',22.4,'Thursday','April','Q2',2024),
('TXN1000005','2024-05-09','18:33:12','CUST100005',31,'Male','Salaried - Government','6-10 LPA','Pune','Maharashtra','Punjab National Bank','Debit Card','BigBasket','Groceries',1890.00,'Success',NULL,'Mobile','Android','5G','Mobile App','Pune','Maharashtra',18.5204,73.8567,'No',5.67,18,'RuPay',200000,NULL,'Regular',9.6,'Thursday','May','Q2',2024),
('TXN1000006','2024-11-11','23:52:09','CUST100006',27,'Male','Freelancer','3-6 LPA','Hyderabad','Telangana','Axis Bank','UPI','Flipkart','E-commerce',24500.00,'Failed','Bank Server Down','Mobile','Android','4G','Mobile App','Hyderabad','Telangana',17.3850,78.4867,'Yes',0.00,0,'RuPay',100000,NULL,'New',4.1,'Monday','November','Q4',2024),
('TXN1000007','2024-12-24','19:20:44','CUST100007',52,'Female','Business Owner','25+ LPA','Delhi','Delhi','Kotak Mahindra Bank','Credit Card','Croma','Electronics',85000.00,'Success',NULL,'POS Terminal','Embedded OS','WiFi','POS','Delhi','Delhi',28.7041,77.1025,'No',850.00,680,'American Express',1000000,700000,'Premium',18.2,'Tuesday','December','Q4',2024);
