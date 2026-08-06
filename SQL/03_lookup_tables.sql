-- =============================================================================
-- FinTech Payment Transaction Analysis
-- File: 03_lookup_tables.sql
-- Purpose: Small dimension/lookup tables used to demonstrate INNER/LEFT/RIGHT
--          JOIN patterns against the main (denormalized) transactions fact
--          table — mirrors how a real warehouse would separate a fact table
--          from slowly-changing dimension tables (region mapping, bank
--          classification).
-- =============================================================================

-- ---------------------------------------------------------------------------
-- DIM: state_region — maps each state to its geographic zone
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS state_region;
CREATE TABLE state_region (
    state   VARCHAR(40) PRIMARY KEY,
    region  VARCHAR(20) NOT NULL
);

INSERT INTO state_region (state, region) VALUES
('Maharashtra','West'), ('Delhi','North'), ('Karnataka','South'),
('Telangana','South'), ('Tamil Nadu','South'), ('West Bengal','East'),
('Gujarat','West'), ('Rajasthan','North'), ('Uttar Pradesh','North'),
('Punjab','North'), ('Madhya Pradesh','Central'), ('Bihar','East'),
('Kerala','South'), ('Assam','East'), ('Odisha','East'), ('Jharkhand','East');

-- ---------------------------------------------------------------------------
-- DIM: bank_type — classifies each bank (used for public vs private analysis)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS bank_type;
CREATE TABLE bank_type (
    bank_name    VARCHAR(40) PRIMARY KEY,
    ownership    VARCHAR(15) NOT NULL,   -- 'Public' or 'Private'
    established  SMALLINT
);

INSERT INTO bank_type (bank_name, ownership, established) VALUES
('State Bank of India','Public',1955), ('Punjab National Bank','Public',1894),
('Bank of Baroda','Public',1908), ('Canara Bank','Public',1906),
('Union Bank of India','Public',1919), ('Bank of India','Public',1906),
('Central Bank of India','Public',1911),
('HDFC Bank','Private',1994), ('ICICI Bank','Private',1994),
('Axis Bank','Private',1993), ('Kotak Mahindra Bank','Private',2003),
('IndusInd Bank','Private',1994), ('Yes Bank','Private',2004),
('IDFC First Bank','Private',2015), ('Federal Bank','Private',1931);

-- Note: this table is intentionally missing a couple of banks that may
-- appear in `transactions` (data drift scenario) so the RIGHT JOIN examples
-- in 04_analysis_queries.sql have a non-trivial NULL case to demonstrate.
