# Step 8 — Business Insights

All figures below are computed directly from `Dataset/fintech_transactions_clean.csv`
(101,232 transactions, Jan–Dec 2024) via the scripts in `Python/`. Each insight states the
number, what it means, and why it matters to the business.

---

**1. UPI dominates transaction volume.** UPI accounts for 58.0% of all transactions (58,694 of
101,232), more than the next three payment modes combined (Debit Card 15.0%, Credit Card 13.0%,
Net Banking 8.1%, Wallet 5.9%) — confirming UPI's position as India's default rail for
everyday digital payments.

**2. UPI is also the most reliable rail.** UPI's failure rate is 6.06%, the lowest of all
five payment modes — versus Net Banking at 13.42% and Wallet at 11.54%. A customer is
more than twice as likely to see a failed payment on Net Banking than on UPI.

**3. Net Banking is the highest-risk mode operationally.** At a 13.42% failure rate, roughly
1 in 7 Net Banking attempts fails — the single biggest addressable lever for improving the
platform-wide success rate, given Net Banking still carries 8.1% of volume.

**4. Overall platform reliability is strong but not best-in-class.** The blended success rate
across all payment modes is 91.37%, with a 7.47% failure rate — competitive, but top-tier UPI
apps in the Indian market typically operate above 97-98% success rates, indicating room to
close a ~6-7 point gap.

**5. Fraud is rare but not negligible.** 1.16% of all transactions are fraud-flagged — small in
share, but see Insight 6 for the direct rupee cost this represents.

**6. Total fraud exposure is quantified at ₹26,12,956** (the sum of Transaction_Amount across
all Fraud_Flag = "Yes" transactions, computed in Step 6/7). This is the number a risk team would
report to leadership as the direct financial cost of confirmed fraud for the period.

**7. Maharashtra is the single largest state market.** Maharashtra generated ₹3.69 crore in
transaction value — 17.8% of total national volume — more than Karnataka (₹2.41 crore) and
Delhi (₹2.28 crore) combined with room to spare.

**8. Revenue is heavily metro-concentrated.** The top 5 states (Maharashtra, Karnataka, Delhi,
Tamil Nadu, Telangana) generate ₹1.22 crore combined, while the bottom 5 states (Kerala, Bihar,
Odisha, Jharkhand, Assam) generate only ₹0.153 crore combined — a ~8x gap between the strongest
and weakest state cohorts.

**9. Assam, Jharkhand, and Odisha are underpenetrated markets.** These three states rank lowest
in transaction value (₹15.5L, ₹17.4L, and ₹20.6L respectively) — flagging them as either genuine
low-opportunity markets or under-marketed regions worth a targeted growth pilot.

**10. Electronics is the top-revenue merchant category.** Electronics generated ₹3.87 crore —
ahead of E-commerce (₹3.22 crore) and Travel (₹2.94 crore) — despite typically lower transaction
*frequency* than categories like Food & Dining, because of a much higher average ticket size.

**11. Croma, Apple Store India, and Samsung Store are the top 3 merchants by revenue**
(₹83.1L, ₹78.9L, ₹76.8L respectively) — all Electronics-category merchants, reinforcing Insight
10 and suggesting Electronics-category merchant partnerships deserve priority commercial focus.

**12. Weekend transaction volume is materially higher than weekday.** Average daily transaction
count is 339 on weekends vs. 252 on weekdays — a **+34.9% weekend uplift** in volume, even
though average ticket size barely moves (₹2,230 weekday vs. ₹2,242 weekend) — the uplift is
driven by transaction *frequency*, not bigger purchases.

**13. Festive season (Oct-Nov) drives the year's clearest seasonality.** October and November
each generate roughly ₹2.48 crore and ₹2.45 crore respectively — 55-60% higher monthly volume
than the Jan-Sep average of ~₹1.54 crore/month — confirming a strong, plannable festive-season
demand spike.

**14. Q4 is the strongest quarter by a wide margin.** Q4 revenue (₹6.87 crore) is 46% higher
than Q1 (₹4.40 crore) and comfortably ahead of Q2 (₹4.69 crore) and Q3 (₹4.73 crore) —
critical for cashflow planning and merchant-side inventory/staffing conversations.

**15. Festive-season average ticket size rises modestly, not dramatically.** The average
transaction value in Oct-Nov (₹2,284) is only 2.8% higher than the rest-of-year average
(₹2,223) — the festive revenue spike (Insight 13) is overwhelmingly a *volume* story, not a
"customers spend more per transaction" story.

**16. Evening is the peak transaction window.** 7 PM (19:00) is the single busiest hour with
8,664 transactions — consistent with post-work-hours shopping, food delivery, and bill payment
behaviour.

**17. Gender split skews moderately male but is not the primary revenue driver.** Male
customers contribute ₹10.80 crore (52.2%) vs. Female customers at ₹9.48 crore (45.8%) — a
real but not dramatic gap, suggesting acquisition/marketing spend need not be heavily gender-
skewed.

**18. Spending is broadly age-agnostic.** Average transaction value is remarkably flat across
age groups (₹2,211-₹2,250 across all five buckets) — age is a weak predictor of *how much* a
customer spends per transaction, though the 56+ group contributes the largest total *volume*
(₹5.73 crore, the biggest single age cohort by headcount).

**19. Mobile is the overwhelming device channel.** 71.7% of all transactions happen on Mobile
devices, versus 14.1% Desktop, 8.2% POS Terminal, and 6.0% Tablet — any UX or performance
investment should be mobile-first by default.

**20. Android dominates the OS mix.** 59.7% of transactions occur on Android vs. 18.1% on iOS —
roughly a 3:1 ratio, mirroring India's broader smartphone OS market share and reinforcing that
Android performance/crash monitoring should be the top engineering priority.

**21. State Bank of India is the single largest bank partner by value.** SBI-linked
transactions total ₹4.16 crore, ahead of HDFC Bank (₹2.81 crore) and ICICI Bank (₹2.61 crore) —
unsurprising given SBI's national footprint, but a useful anchor for negotiating settlement/
interchange terms.

**22. Private banks collectively out-transact public banks.** Private-sector banks (HDFC,
ICICI, Axis, Kotak, IndusInd, Yes, IDFC First, Federal) generate ₹11.25 crore vs. ₹9.44 crore
from public-sector banks — a 54:46 split despite SBI alone being the single largest bank.

**23. Cashback spend is tightly controlled relative to revenue.** Total cashback disbursed
(₹11.6 lakh) is just 0.56% of total transaction revenue (₹20.69 crore) — a lean incentive
structure that still returns ~₹177 of revenue for every ₹1 of cashback spent (see Insight 26).

**24. Return on Cashback is exceptionally strong at ~177x.** For every ₹1 spent on cashback,
the platform generates ₹177 of gross transaction revenue — indicating meaningful headroom to
*increase* cashback investment in underperforming segments/states without breaking unit
economics, as long as incrementality (not just correlation) is validated via a controlled test.

**25. Revenue is highly concentrated in a small customer base (Pareto pattern).** The top 20%
of customers by spend generate 64.5% of total transaction value — a textbook Pareto
distribution that argues strongly for a tiered retention/loyalty strategy over one-size-fits-
all marketing.

**26. "Regular" segment customers are the backbone of revenue.** The Regular customer segment
alone contributes ₹11.91 crore (57.5% of total revenue), more than New, Premium, and Dormant-
Reactivated combined — retention of this segment matters more to the P&L than acquisition of
new customers in the short run.

**27. New customers carry a measurably higher fraud rate.** The "New" customer segment shows a
1.37% fraud rate versus 1.03% for "Regular" customers — a ~33% relative elevation, consistent
with fraud rings disproportionately targeting freshly-onboarded (less-verified) accounts.

**28. Web channel transactions are the riskiest channel for fraud.** The Web channel shows a
1.46% fraud rate vs. just 0.90% for QR Code transactions — a ~62% relative difference,
suggesting card-not-present web checkouts deserve stronger step-up authentication than in-
person QR payments.

**29. Desktop devices show the highest fraud rate among device types.** Desktop transactions
have a 1.32% fraud rate vs. 1.13% for Mobile and 1.15% for Tablet — combined with Insight 28,
this points to browser-based/card-not-present flows as the platform's primary fraud surface.

**30. Night-hour transactions carry disproportionate fraud risk.** Transactions between
12:00 AM-4:59 AM show a 1.52% fraud rate versus the 1.16% overall average — a ~31% relative
elevation, validating night-hour transactions as a legitimate risk-scoring input (see Step 7).

**31. "Card Declined by Issuer" is the single most common failure reason.** It accounts for
1,142 of all failed transactions — the largest single failure bucket, ahead of Merchant Server
Timeout (980) and Daily Limit Exceeded (935) — indicating issuer-side authorization rules (not
just platform infrastructure) are a major failure driver worth a joint review with issuing
banks.

**32. Credit card utilization sits at a moderate 45.1% on average.** Across all Credit Card
transactions with a recorded limit, customers are using 45.1% of their available credit on
average — healthy in aggregate, but the tail of high-utilization customers (see the
Credit_Utilization_Pct banding in SQL Query 13) represents a real overextension/default-risk
subgroup worth monitoring.

**33. Weekend failure rates are statistically flat vs. weekdays.** Failure rate is 7.55% on
weekends vs. 7.44% on weekdays — reliability does not meaningfully degrade under weekend peak
load, a positive signal for current infrastructure capacity.

**34. High-value customers (top 1%) transact above a ₹74,804 lifetime-spend threshold.** This
is a concrete, actionable cutoff for defining a "VIP"/Premium relationship-management tier in
CRM and marketing systems.

---
*Next: [Step 9 — Recommendations](06_Recommendations.md)*
