-- =============================================================================
-- FinTech Payment Transaction Analysis
-- File: 01_schema.sql
-- Purpose: DDL to create the transactions table and supporting indexes/views.
-- Dialect: Written for PostgreSQL 13+ / MySQL 8+ compatible syntax.
--          (MySQL note: replace BOOLEAN with TINYINT(1) if needed; both
--          engines listed here support CTEs and window functions natively.)
-- =============================================================================

DROP TABLE IF EXISTS transactions;

CREATE TABLE transactions (
    transaction_id          VARCHAR(20)     PRIMARY KEY,
    transaction_date        DATE            NOT NULL,
    transaction_time        TIME            NOT NULL,
    customer_id             VARCHAR(20)     NOT NULL,
    age                     SMALLINT        CHECK (age BETWEEN 18 AND 90),
    gender                  VARCHAR(10),
    occupation               VARCHAR(30),
    income_group            VARCHAR(15),
    city                    VARCHAR(40),
    state                   VARCHAR(40),
    bank_name               VARCHAR(40),
    payment_mode            VARCHAR(20),
    merchant                VARCHAR(40),
    merchant_category       VARCHAR(30),
    transaction_amount      DECIMAL(12, 2)  NOT NULL CHECK (transaction_amount > 0),
    transaction_status      VARCHAR(10)     NOT NULL CHECK (transaction_status IN ('Success','Failed','Pending')),
    failure_reason          VARCHAR(50),
    device_type             VARCHAR(20),
    operating_system        VARCHAR(20),
    network_type            VARCHAR(10),
    transaction_channel     VARCHAR(20),
    merchant_city            VARCHAR(40),
    merchant_state           VARCHAR(40),
    latitude                 DECIMAL(9, 6),
    longitude                DECIMAL(9, 6),
    fraud_flag               VARCHAR(3)      CHECK (fraud_flag IN ('Yes','No')),
    cashback                 DECIMAL(10, 2)  DEFAULT 0,
    reward_points             INT             DEFAULT 0,
    card_type                VARCHAR(30),
    credit_limit              DECIMAL(12, 2),
    remaining_limit            DECIMAL(12, 2),
    customer_segment          VARCHAR(25),
    transaction_duration        DECIMAL(6, 1),
    weekday                   VARCHAR(10),
    month                     VARCHAR(10),
    quarter                   VARCHAR(2),
    year                      SMALLINT
);

-- ---------------------------------------------------------------------------
-- INDEXES
-- Rationale: the queries in 03_analysis_queries.sql filter/group most
-- frequently by date, customer, payment mode, merchant, state, and fraud/
-- status flags — each gets a dedicated index so query plans use an index
-- scan instead of a full table scan on a 100k+ row table.
-- ---------------------------------------------------------------------------
CREATE INDEX idx_txn_date        ON transactions (transaction_date);
CREATE INDEX idx_customer_id     ON transactions (customer_id);
CREATE INDEX idx_payment_mode    ON transactions (payment_mode);
CREATE INDEX idx_merchant        ON transactions (merchant);
CREATE INDEX idx_state           ON transactions (state);
CREATE INDEX idx_status          ON transactions (transaction_status);
CREATE INDEX idx_fraud_flag      ON transactions (fraud_flag);
CREATE INDEX idx_bank_name       ON transactions (bank_name);
-- Composite index for the very common "date range + status" query pattern
CREATE INDEX idx_date_status     ON transactions (transaction_date, transaction_status);

-- ---------------------------------------------------------------------------
-- LOAD DATA
-- ---------------------------------------------------------------------------
-- PostgreSQL:
--   \copy transactions FROM 'Dataset/fintech_transactions_clean.csv' WITH (FORMAT csv, HEADER true);
--   (Only the columns matching this schema should be selected from the wider
--    cleaned CSV — see SQL/02_load_data_notes.sql for a staging-table approach
--    that lets you load the full 47-column cleaned file first, then insert
--    only schema-matched columns into `transactions`.)
--
-- MySQL:
--   LOAD DATA LOCAL INFILE 'Dataset/fintech_transactions_clean.csv'
--   INTO TABLE transactions
--   FIELDS TERMINATED BY ',' ENCLOSED BY '"'
--   LINES TERMINATED BY '\n'
--   IGNORE 1 ROWS;
