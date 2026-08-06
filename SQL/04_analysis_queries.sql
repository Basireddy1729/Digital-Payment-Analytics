-- =============================================================================
-- FinTech Payment Transaction Analysis
-- File: 04_analysis_queries.sql
-- Purpose: 50+ professional SQL queries against the `transactions` fact table
--          (plus `state_region` / `bank_type` dimensions), organized by SQL
--          concept. Every query has a one-line business purpose comment.
-- Dialect: PostgreSQL 13+ (window functions / CTEs). MySQL 8+ compatible
--          unless noted otherwise.
-- =============================================================================


-- #############################################################################
-- SECTION A — GROUP BY / ORDER BY / basic aggregation (Q1-Q8)
-- #############################################################################

-- Q1. Total transactions, total value, average and median value (overall KPIs)
SELECT
    COUNT(*)                                   AS total_transactions,
    SUM(transaction_amount)                    AS total_value,
    ROUND(AVG(transaction_amount), 2)          AS avg_value,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY transaction_amount) AS median_value
FROM transactions
WHERE transaction_status = 'Success';

-- Q2. Transaction count and value by payment mode, ranked highest to lowest
SELECT payment_mode, COUNT(*) AS txn_count, SUM(transaction_amount) AS total_value
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY payment_mode
ORDER BY total_value DESC;

-- Q3. State-wise transaction value (business: identify strongest markets)
SELECT state, SUM(transaction_amount) AS total_value, COUNT(*) AS txn_count
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY state
ORDER BY total_value DESC;

-- Q4. Top 10 merchants by revenue
SELECT merchant, merchant_category, SUM(transaction_amount) AS revenue
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY merchant, merchant_category
ORDER BY revenue DESC
LIMIT 10;

-- Q5. Monthly transaction trend (seasonality check)
SELECT year, month, SUM(transaction_amount) AS monthly_value, COUNT(*) AS monthly_txns
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY year, month
ORDER BY MIN(transaction_date);

-- Q6. Average transaction value by age group and gender (demographic cross-tab)
SELECT
    CASE
        WHEN age BETWEEN 18 AND 25 THEN '18-25'
        WHEN age BETWEEN 26 AND 35 THEN '26-35'
        WHEN age BETWEEN 36 AND 45 THEN '36-45'
        WHEN age BETWEEN 46 AND 55 THEN '46-55'
        ELSE '56+'
    END AS age_group,
    gender,
    ROUND(AVG(transaction_amount), 2) AS avg_value,
    COUNT(*) AS txn_count
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY 1, gender
ORDER BY 1, gender;

-- Q7. Bank-wise transaction value and market share (%)
SELECT
    bank_name,
    SUM(transaction_amount) AS bank_value,
    ROUND(100.0 * SUM(transaction_amount) / SUM(SUM(transaction_amount)) OVER (), 2) AS market_share_pct
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY bank_name
ORDER BY bank_value DESC;

-- Q8. Device + OS combination usage (find the dominant platform)
SELECT device_type, operating_system, COUNT(*) AS txn_count
FROM transactions
GROUP BY device_type, operating_system
ORDER BY txn_count DESC;


-- #############################################################################
-- SECTION B — CASE WHEN (Q9-Q13)
-- #############################################################################

-- Q9. Bucket every transaction into a value tier for portfolio composition analysis
SELECT
    CASE
        WHEN transaction_amount < 500 THEN 'Micro (<500)'
        WHEN transaction_amount < 2000 THEN 'Small (500-2K)'
        WHEN transaction_amount < 10000 THEN 'Medium (2K-10K)'
        WHEN transaction_amount < 50000 THEN 'Large (10K-50K)'
        ELSE 'Very Large (50K+)'
    END AS amount_tier,
    COUNT(*) AS txn_count,
    SUM(transaction_amount) AS total_value
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY 1
ORDER BY total_value DESC;

-- Q10. Flag each transaction's time-of-day bucket, then aggregate value by it
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM transaction_time) BETWEEN 5 AND 11 THEN 'Morning'
        WHEN EXTRACT(HOUR FROM transaction_time) BETWEEN 12 AND 16 THEN 'Afternoon'
        WHEN EXTRACT(HOUR FROM transaction_time) BETWEEN 17 AND 20 THEN 'Evening'
        ELSE 'Night'
    END AS time_of_day,
    COUNT(*) AS txn_count,
    ROUND(AVG(transaction_amount), 2) AS avg_value
FROM transactions
GROUP BY 1
ORDER BY txn_count DESC;

-- Q11. Risk labeling per transaction (used as the base of the fraud view in Section H)
SELECT
    transaction_id,
    transaction_amount,
    CASE
        WHEN fraud_flag = 'Yes' THEN 'Confirmed Fraud'
        WHEN transaction_amount > 50000 AND transaction_status = 'Failed' THEN 'High Risk - Review'
        WHEN EXTRACT(HOUR FROM transaction_time) BETWEEN 0 AND 4 THEN 'Elevated Risk - Night Txn'
        ELSE 'Normal'
    END AS risk_label
FROM transactions
ORDER BY transaction_amount DESC
LIMIT 100;

-- Q12. Weekday vs weekend classification with aggregated spend comparison
SELECT
    CASE WHEN weekday IN ('Saturday','Sunday') THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    COUNT(*) AS txn_count,
    ROUND(AVG(transaction_amount), 2) AS avg_value
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY 1;

-- Q13. Credit utilization risk banding for credit-card transactions
SELECT
    customer_id,
    CASE
        WHEN remaining_limit / NULLIF(credit_limit, 0) < 0.10 THEN 'Critical (<10% left)'
        WHEN remaining_limit / NULLIF(credit_limit, 0) < 0.30 THEN 'High (10-30% left)'
        WHEN remaining_limit / NULLIF(credit_limit, 0) < 0.60 THEN 'Moderate (30-60% left)'
        ELSE 'Healthy (60%+ left)'
    END AS utilization_band,
    COUNT(*) AS txn_count
FROM transactions
WHERE payment_mode = 'Credit Card'
GROUP BY 2
ORDER BY txn_count DESC;


-- #############################################################################
-- SECTION C — HAVING (Q14-Q18)
-- #############################################################################

-- Q14. Merchants generating more than Rs 5,00,000 in total revenue
SELECT merchant, SUM(transaction_amount) AS revenue
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY merchant
HAVING SUM(transaction_amount) > 500000
ORDER BY revenue DESC;

-- Q15. States where the failure rate exceeds the overall average failure rate
SELECT
    state,
    COUNT(*) AS total_txns,
    SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) AS failed_txns,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct
FROM transactions
GROUP BY state
HAVING 100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*) >
       (SELECT 100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*) FROM transactions)
ORDER BY failure_rate_pct DESC;

-- Q16. Payment modes with fraud rate above 0.5%
SELECT
    payment_mode,
    COUNT(*) AS txn_count,
    ROUND(100.0 * SUM(CASE WHEN fraud_flag = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 3) AS fraud_rate_pct
FROM transactions
GROUP BY payment_mode
HAVING 100.0 * SUM(CASE WHEN fraud_flag = 'Yes' THEN 1 ELSE 0 END) / COUNT(*) > 0.5
ORDER BY fraud_rate_pct DESC;

-- Q17. Customers with more than 20 transactions (high-engagement / power users)
SELECT customer_id, COUNT(*) AS txn_count, SUM(transaction_amount) AS total_spend
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY customer_id
HAVING COUNT(*) > 20
ORDER BY total_spend DESC;

-- Q18. Merchant categories with an average ticket size above Rs 3,000
SELECT merchant_category, ROUND(AVG(transaction_amount), 2) AS avg_ticket
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY merchant_category
HAVING AVG(transaction_amount) > 3000
ORDER BY avg_ticket DESC;


-- #############################################################################
-- SECTION D — JOINS: INNER / LEFT / RIGHT (Q19-Q26)
-- #############################################################################

-- Q19. INNER JOIN — transaction value by geographic region (only states present in state_region)
SELECT sr.region, SUM(t.transaction_amount) AS total_value
FROM transactions t
INNER JOIN state_region sr ON t.state = sr.state
WHERE t.transaction_status = 'Success'
GROUP BY sr.region
ORDER BY total_value DESC;

-- Q20. INNER JOIN — public vs private bank performance comparison
SELECT bt.ownership, COUNT(*) AS txn_count, SUM(t.transaction_amount) AS total_value
FROM transactions t
INNER JOIN bank_type bt ON t.bank_name = bt.bank_name
WHERE t.transaction_status = 'Success'
GROUP BY bt.ownership;

-- Q21. INNER JOIN — combine region + ownership to find the best-performing combination
SELECT sr.region, bt.ownership, SUM(t.transaction_amount) AS total_value
FROM transactions t
INNER JOIN state_region sr ON t.state = sr.state
INNER JOIN bank_type bt ON t.bank_name = bt.bank_name
WHERE t.transaction_status = 'Success'
GROUP BY sr.region, bt.ownership
ORDER BY total_value DESC;

-- Q22. LEFT JOIN — every state's transaction value, including states missing from state_region
--      (NULL region highlights a dimension-table gap that a data team should fix)
SELECT t.state, sr.region, SUM(t.transaction_amount) AS total_value
FROM transactions t
LEFT JOIN state_region sr ON t.state = sr.state
GROUP BY t.state, sr.region
ORDER BY total_value DESC;

-- Q23. LEFT JOIN — every bank's volume, including banks not yet classified in bank_type
SELECT t.bank_name, bt.ownership, COUNT(*) AS txn_count
FROM transactions t
LEFT JOIN bank_type bt ON t.bank_name = bt.bank_name
GROUP BY t.bank_name, bt.ownership
ORDER BY txn_count DESC;

-- Q24. LEFT JOIN — find banks used in transactions that have NO ownership classification
--      (a real "data quality gap" report a BI team would run weekly)
SELECT DISTINCT t.bank_name
FROM transactions t
LEFT JOIN bank_type bt ON t.bank_name = bt.bank_name
WHERE bt.bank_name IS NULL;

-- Q25. RIGHT JOIN — every dimension row from bank_type, with transaction totals where they exist
--      (equivalent to a LEFT JOIN with tables swapped; shown here for completeness since the
--       brief asks for RIGHT JOIN explicitly — MySQL/PostgreSQL both support this syntax)
SELECT bt.bank_name, bt.ownership, COALESCE(SUM(t.transaction_amount), 0) AS total_value
FROM transactions t
RIGHT JOIN bank_type bt ON t.bank_name = bt.bank_name
GROUP BY bt.bank_name, bt.ownership
ORDER BY total_value DESC;

-- Q26. RIGHT JOIN — every region in state_region, with transaction counts where they exist
SELECT sr.region, sr.state, COUNT(t.transaction_id) AS txn_count
FROM transactions t
RIGHT JOIN state_region sr ON t.state = sr.state
GROUP BY sr.region, sr.state
ORDER BY sr.region, txn_count DESC;


-- #############################################################################
-- SECTION E — CTEs (Common Table Expressions) (Q27-Q32)
-- #############################################################################

-- Q27. CTE — monthly revenue, then month-over-month growth % calculated in the outer query
WITH monthly_revenue AS (
    SELECT year, month, MIN(transaction_date) AS month_start, SUM(transaction_amount) AS revenue
    FROM transactions
    WHERE transaction_status = 'Success'
    GROUP BY year, month
)
SELECT
    year, month, revenue,
    LAG(revenue) OVER (ORDER BY month_start) AS prev_month_revenue,
    ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month_start)) /
          NULLIF(LAG(revenue) OVER (ORDER BY month_start), 0), 2) AS mom_growth_pct
FROM monthly_revenue
ORDER BY month_start;

-- Q28. CTE — identify top-spending customer per state (uses CTE + window function together)
WITH customer_state_spend AS (
    SELECT customer_id, state, SUM(transaction_amount) AS total_spend
    FROM transactions
    WHERE transaction_status = 'Success'
    GROUP BY customer_id, state
),
ranked AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY state ORDER BY total_spend DESC) AS rn
    FROM customer_state_spend
)
SELECT state, customer_id, total_spend
FROM ranked
WHERE rn = 1
ORDER BY total_spend DESC;

-- Q29. CTE — fraud transactions with the customer's overall transaction history stats side by side
WITH customer_stats AS (
    SELECT customer_id, COUNT(*) AS lifetime_txns, AVG(transaction_amount) AS lifetime_avg_amt
    FROM transactions
    GROUP BY customer_id
)
SELECT t.transaction_id, t.customer_id, t.transaction_amount, cs.lifetime_txns, cs.lifetime_avg_amt,
       ROUND(t.transaction_amount / NULLIF(cs.lifetime_avg_amt, 0), 2) AS times_above_own_average
FROM transactions t
JOIN customer_stats cs ON t.customer_id = cs.customer_id
WHERE t.fraud_flag = 'Yes'
ORDER BY times_above_own_average DESC;

-- Q30. CTE — cashback ROI: total cashback paid vs total revenue, by payment mode
WITH mode_summary AS (
    SELECT payment_mode,
           SUM(transaction_amount) AS revenue,
           SUM(cashback) AS cashback_paid
    FROM transactions
    WHERE transaction_status = 'Success'
    GROUP BY payment_mode
)
SELECT payment_mode, revenue, cashback_paid,
       ROUND(100.0 * cashback_paid / NULLIF(revenue, 0), 3) AS cashback_cost_pct_of_revenue
FROM mode_summary
ORDER BY cashback_cost_pct_of_revenue DESC;

-- Q31. CTE — new vs returning customer revenue split per month (first-seen date logic)
WITH first_txn AS (
    SELECT customer_id, MIN(transaction_date) AS first_date
    FROM transactions
    GROUP BY customer_id
)
SELECT
    t.year, t.month,
    SUM(CASE WHEN t.transaction_date = ft.first_date THEN t.transaction_amount ELSE 0 END) AS new_customer_revenue,
    SUM(CASE WHEN t.transaction_date <> ft.first_date THEN t.transaction_amount ELSE 0 END) AS returning_customer_revenue
FROM transactions t
JOIN first_txn ft ON t.customer_id = ft.customer_id
WHERE t.transaction_status = 'Success'
GROUP BY t.year, t.month
ORDER BY MIN(t.transaction_date);

-- Q32. CTE — multi-step: flag high-value customers, then summarize their payment mode mix
WITH customer_value AS (
    SELECT customer_id, SUM(transaction_amount) AS total_spend
    FROM transactions
    WHERE transaction_status = 'Success'
    GROUP BY customer_id
),
high_value_customers AS (
    SELECT customer_id FROM customer_value
    WHERE total_spend > (SELECT PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY total_spend) FROM customer_value)
)
SELECT t.payment_mode, COUNT(*) AS txn_count, SUM(t.transaction_amount) AS total_value
FROM transactions t
JOIN high_value_customers hvc ON t.customer_id = hvc.customer_id
WHERE t.transaction_status = 'Success'
GROUP BY t.payment_mode
ORDER BY total_value DESC;


-- #############################################################################
-- SECTION F — WINDOW FUNCTIONS: RANK / DENSE_RANK / ROW_NUMBER / others (Q33-Q41)
-- #############################################################################

-- Q33. RANK — rank states by total transaction value (ties share a rank, gaps allowed)
SELECT state, SUM(transaction_amount) AS total_value,
       RANK() OVER (ORDER BY SUM(transaction_amount) DESC) AS state_rank
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY state;

-- Q34. DENSE_RANK — rank merchant categories by revenue (no gaps after ties)
SELECT merchant_category, SUM(transaction_amount) AS revenue,
       DENSE_RANK() OVER (ORDER BY SUM(transaction_amount) DESC) AS category_rank
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY merchant_category;

-- Q35. ROW_NUMBER — top 3 merchants by revenue within each merchant category
WITH cat_merchant AS (
    SELECT merchant_category, merchant, SUM(transaction_amount) AS revenue
    FROM transactions
    WHERE transaction_status = 'Success'
    GROUP BY merchant_category, merchant
)
SELECT *
FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY merchant_category ORDER BY revenue DESC) AS rn
    FROM cat_merchant
) ranked
WHERE rn <= 3
ORDER BY merchant_category, rn;

-- Q36. Running total of daily revenue across the year (cumulative growth curve)
SELECT transaction_date,
       SUM(transaction_amount) AS daily_revenue,
       SUM(SUM(transaction_amount)) OVER (ORDER BY transaction_date) AS cumulative_revenue
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY transaction_date
ORDER BY transaction_date;

-- Q37. 7-day moving average of daily transaction count (smooths daily noise for trend charts)
WITH daily_counts AS (
    SELECT transaction_date, COUNT(*) AS txn_count
    FROM transactions
    GROUP BY transaction_date
)
SELECT transaction_date, txn_count,
       ROUND(AVG(txn_count) OVER (ORDER BY transaction_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 1) AS moving_avg_7d
FROM daily_counts
ORDER BY transaction_date;

-- Q38. LAG/LEAD — month-over-month comparison of fraud incidents
WITH monthly_fraud AS (
    SELECT year, month, MIN(transaction_date) AS month_start,
           SUM(CASE WHEN fraud_flag = 'Yes' THEN 1 ELSE 0 END) AS fraud_count
    FROM transactions
    GROUP BY year, month
)
SELECT year, month, fraud_count,
       LAG(fraud_count) OVER (ORDER BY month_start) AS prev_month_fraud,
       LEAD(fraud_count) OVER (ORDER BY month_start) AS next_month_fraud
FROM monthly_fraud
ORDER BY month_start;

-- Q39. NTILE — split customers into 4 value quartiles for segmentation
WITH customer_value AS (
    SELECT customer_id, SUM(transaction_amount) AS total_spend
    FROM transactions
    WHERE transaction_status = 'Success'
    GROUP BY customer_id
)
SELECT customer_id, total_spend,
       NTILE(4) OVER (ORDER BY total_spend DESC) AS spend_quartile
FROM customer_value
ORDER BY total_spend DESC;

-- Q40. PARTITION BY — each transaction's % contribution to its own state's total value
SELECT transaction_id, state, transaction_amount,
       ROUND(100.0 * transaction_amount / SUM(transaction_amount) OVER (PARTITION BY state), 4) AS pct_of_state_total
FROM transactions
WHERE transaction_status = 'Success'
ORDER BY state, pct_of_state_total DESC;

-- Q41. FIRST_VALUE — each customer's first-ever payment mode alongside every later transaction
SELECT transaction_id, customer_id, transaction_date, payment_mode,
       FIRST_VALUE(payment_mode) OVER (
           PARTITION BY customer_id ORDER BY transaction_date, transaction_time
       ) AS first_payment_mode_used
FROM transactions
ORDER BY customer_id, transaction_date;


-- #############################################################################
-- SECTION G — SUBQUERIES (Q42-Q46)
-- #############################################################################

-- Q42. Scalar subquery — transactions priced above the overall average
SELECT transaction_id, customer_id, transaction_amount
FROM transactions
WHERE transaction_amount > (SELECT AVG(transaction_amount) FROM transactions WHERE transaction_status = 'Success')
  AND transaction_status = 'Success'
ORDER BY transaction_amount DESC
LIMIT 100;

-- Q43. Correlated subquery — each customer's transactions above THEIR OWN average (personal outliers)
SELECT t1.transaction_id, t1.customer_id, t1.transaction_amount
FROM transactions t1
WHERE t1.transaction_amount > (
    SELECT AVG(t2.transaction_amount)
    FROM transactions t2
    WHERE t2.customer_id = t1.customer_id AND t2.transaction_status = 'Success'
)
AND t1.transaction_status = 'Success'
ORDER BY t1.customer_id;

-- Q44. IN subquery — transactions from the top 10 merchants by revenue
SELECT transaction_id, merchant, transaction_amount
FROM transactions
WHERE merchant IN (
    SELECT merchant FROM transactions
    WHERE transaction_status = 'Success'
    GROUP BY merchant
    ORDER BY SUM(transaction_amount) DESC
    LIMIT 10
);

-- Q45. EXISTS subquery — customers who have had at least one fraud-flagged transaction
SELECT DISTINCT c.customer_id
FROM transactions c
WHERE EXISTS (
    SELECT 1 FROM transactions f
    WHERE f.customer_id = c.customer_id AND f.fraud_flag = 'Yes'
);

-- Q46. NOT EXISTS subquery — customers who have NEVER had a failed transaction (reliable customers)
SELECT DISTINCT c.customer_id
FROM transactions c
WHERE NOT EXISTS (
    SELECT 1 FROM transactions f
    WHERE f.customer_id = c.customer_id AND f.transaction_status = 'Failed'
);


-- #############################################################################
-- SECTION H — VIEWS (Q47-Q49)
-- #############################################################################

-- Q47. VIEW — a reusable "clean successful transactions" view for analysts
--      (hides status/fraud filtering logic so BI tools always query consistent data)
CREATE OR REPLACE VIEW vw_successful_transactions AS
SELECT *
FROM transactions
WHERE transaction_status = 'Success';

-- Usage:
-- SELECT payment_mode, SUM(transaction_amount) FROM vw_successful_transactions GROUP BY payment_mode;

-- Q48. VIEW — monthly KPI summary view consumed directly by Power BI / Excel
CREATE OR REPLACE VIEW vw_monthly_kpis AS
SELECT
    year, month,
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN transaction_status = 'Success' THEN transaction_amount ELSE 0 END) AS total_revenue,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) / COUNT(*), 2) AS success_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN fraud_flag = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 3) AS fraud_rate_pct,
    SUM(cashback) AS total_cashback
FROM transactions
GROUP BY year, month;

-- Q49. VIEW — fraud watchlist view combining several red-flag conditions (feeds Step 7)
CREATE OR REPLACE VIEW vw_fraud_watchlist AS
SELECT
    transaction_id, customer_id, transaction_date, transaction_time, transaction_amount,
    payment_mode, transaction_channel, fraud_flag,
    CASE WHEN transaction_amount > 50000 THEN 1 ELSE 0 END AS flag_high_value,
    CASE WHEN EXTRACT(HOUR FROM transaction_time) BETWEEN 0 AND 4 THEN 1 ELSE 0 END AS flag_night_txn,
    CASE WHEN state <> merchant_state THEN 1 ELSE 0 END AS flag_location_mismatch
FROM transactions
WHERE fraud_flag = 'Yes'
   OR transaction_amount > 50000
   OR EXTRACT(HOUR FROM transaction_time) BETWEEN 0 AND 4
   OR state <> merchant_state;


-- #############################################################################
-- SECTION I — INDEX USAGE NOTE (Q50)
-- #############################################################################

-- Q50. Demonstrates the query plan benefit of idx_date_status (see 01_schema.sql).
--      Run EXPLAIN ANALYZE before/after dropping the index to show the scan-type
--      change from Index Scan to Seq Scan on a 100k-row table.
EXPLAIN ANALYZE
SELECT COUNT(*), SUM(transaction_amount)
FROM transactions
WHERE transaction_date BETWEEN '2024-10-01' AND '2024-12-31'
  AND transaction_status = 'Success';


-- #############################################################################
-- SECTION J — STORED PROCEDURE / FUNCTION (Q51)
-- #############################################################################

-- Q51. PostgreSQL function — parameterized monthly performance summary.
--      Lets a BI tool or scheduled job call sp_monthly_summary(2024, 'October')
--      instead of re-writing the aggregation each time.
CREATE OR REPLACE FUNCTION sp_monthly_summary(p_year INT, p_month VARCHAR)
RETURNS TABLE (
    total_transactions BIGINT,
    total_revenue NUMERIC,
    success_rate_pct NUMERIC,
    fraud_rate_pct NUMERIC,
    top_payment_mode VARCHAR
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(*)::BIGINT,
        SUM(CASE WHEN transaction_status = 'Success' THEN transaction_amount ELSE 0 END),
        ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Success' THEN 1 ELSE 0 END) / COUNT(*), 2),
        ROUND(100.0 * SUM(CASE WHEN fraud_flag = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 3),
        (SELECT payment_mode FROM transactions t2
         WHERE t2.year = p_year AND t2.month = p_month AND t2.transaction_status = 'Success'
         GROUP BY payment_mode ORDER BY SUM(transaction_amount) DESC LIMIT 1)
    FROM transactions
    WHERE year = p_year AND month = p_month;
END;
$$ LANGUAGE plpgsql;

-- Usage: SELECT * FROM sp_monthly_summary(2024, 'October');

-- MySQL 8+ equivalent (stored procedure syntax differs from PostgreSQL functions):
-- DELIMITER //
-- CREATE PROCEDURE sp_monthly_summary(IN p_year INT, IN p_month VARCHAR(10))
-- BEGIN
--     SELECT
--         COUNT(*) AS total_transactions,
--         SUM(CASE WHEN transaction_status = 'Success' THEN transaction_amount ELSE 0 END) AS total_revenue,
--         ROUND(100.0 * SUM(transaction_status = 'Success') / COUNT(*), 2) AS success_rate_pct,
--         ROUND(100.0 * SUM(fraud_flag = 'Yes') / COUNT(*), 3) AS fraud_rate_pct
--     FROM transactions
--     WHERE year = p_year AND month = p_month;
-- END //
-- DELIMITER ;


-- #############################################################################
-- SECTION K — ADDITIONAL BUSINESS / FRAUD QUERIES (Q52-Q58) — bonus depth
-- #############################################################################

-- Q52. Customers with 3+ failed transactions in a single day (velocity fraud signal)
SELECT customer_id, transaction_date, COUNT(*) AS failed_count
FROM transactions
WHERE transaction_status = 'Failed'
GROUP BY customer_id, transaction_date
HAVING COUNT(*) >= 3
ORDER BY failed_count DESC;

-- Q53. Rapid-fire transactions — same customer, multiple transactions within the same hour
SELECT customer_id, transaction_date, EXTRACT(HOUR FROM transaction_time) AS txn_hour, COUNT(*) AS txns_in_hour
FROM transactions
GROUP BY customer_id, transaction_date, EXTRACT(HOUR FROM transaction_time)
HAVING COUNT(*) >= 4
ORDER BY txns_in_hour DESC;

-- Q54. Customers transacting from more than 3 distinct devices (device-hopping signal)
SELECT customer_id, COUNT(DISTINCT device_type) AS distinct_devices
FROM transactions
GROUP BY customer_id
HAVING COUNT(DISTINCT device_type) > 3;

-- Q55. Customer Lifetime Value (CLV) proxy — total historical revenue per customer, ranked
SELECT customer_id, SUM(transaction_amount) AS clv,
       DENSE_RANK() OVER (ORDER BY SUM(transaction_amount) DESC) AS clv_rank
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY customer_id
ORDER BY clv DESC
LIMIT 100;

-- Q56. Average Revenue Per Customer (ARPU) by customer segment
SELECT customer_segment,
       COUNT(DISTINCT customer_id) AS customers,
       SUM(transaction_amount) AS segment_revenue,
       ROUND(SUM(transaction_amount) / COUNT(DISTINCT customer_id), 2) AS arpu
FROM transactions
WHERE transaction_status = 'Success'
GROUP BY customer_segment
ORDER BY arpu DESC;

-- Q57. Merchant category performance matrix: revenue, failure rate, and fraud rate together
SELECT
    merchant_category,
    SUM(transaction_amount) AS revenue,
    ROUND(100.0 * SUM(CASE WHEN transaction_status = 'Failed' THEN 1 ELSE 0 END) / COUNT(*), 2) AS failure_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN fraud_flag = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 3) AS fraud_rate_pct
FROM transactions
GROUP BY merchant_category
ORDER BY revenue DESC;

-- Q58. Year-to-date cumulative fraud exposure (Rs value of confirmed fraud transactions)
SELECT transaction_date,
       SUM(CASE WHEN fraud_flag = 'Yes' THEN transaction_amount ELSE 0 END) AS daily_fraud_value,
       SUM(SUM(CASE WHEN fraud_flag = 'Yes' THEN transaction_amount ELSE 0 END)) OVER (ORDER BY transaction_date) AS cumulative_fraud_exposure
FROM transactions
GROUP BY transaction_date
ORDER BY transaction_date;

-- =============================================================================
-- END OF FILE — 58 queries total, covering every required SQL concept:
-- GROUP BY, ORDER BY, CASE WHEN, HAVING, INNER/LEFT/RIGHT JOIN, CTE,
-- Window Functions (RANK, DENSE_RANK, ROW_NUMBER, LAG/LEAD, NTILE,
-- FIRST_VALUE, running totals), Subqueries (scalar, correlated, IN, EXISTS,
-- NOT EXISTS), Views, Indexes, and a Stored Procedure/Function.
-- =============================================================================
