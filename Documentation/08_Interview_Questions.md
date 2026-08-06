# Step 15 — Interview Preparation: 50 Questions & Answers

Organized by topic, each answer written to be spoken naturally in an interview and, where
relevant, tied back to this project's specific numbers so you can speak from real experience
rather than theory.

---

## Finance (Q1-5)

**Q1. What is Customer Lifetime Value (CLV) and how did you calculate it in this project?**
CLV is the total value a customer generates over their relationship with the business. In this
project I used a historical-realized proxy — sum of `Transaction_Amount` per `Customer_ID` over
the observed period (average ₹9,364 per customer) — and noted in the report that a full
predictive CLV would multiply Average Order Value × Purchase Frequency × Expected Customer
Lifespan. For a 12-month analysis window, the historical-realized number is the more honest
metric since it doesn't require assuming a churn/retention model I haven't validated.

**Q2. Explain ARPU and why it matters for a FinTech company.**
ARPU (Average Revenue Per Customer) = Total Revenue ÷ Distinct Customers. It's the standard
unit-economics metric that tells you how much revenue a "typical" active customer generates —
used to size how much you can afford to spend on customer acquisition (CAC) while staying
profitable. In this project, ARPU came out to ₹9,364, identical to average CLV since the
analysis window is the full dataset period.

**Q3. How would you calculate Return on Cashback, and what did you find?**
Return on Cashback = (Revenue − Cashback Cost) ÷ Cashback Cost — it tells you how many rupees
of revenue you generate for every rupee spent on cashback incentives. I found cashback cost was
only 0.56% of total revenue but generated a ~177x return, meaning the business has real
headroom to invest more in cashback in underperforming segments, as long as any increase is
tested for incrementality and not just correlated growth.

**Q4. What's the difference between a success ratio and a risk score, and why build both?**
Success/failure ratios are descriptive — they tell you what already happened. A risk score is
predictive/diagnostic — I built a composite Risk Score (0-100) weighting Fraud Rate at 70% and
Failure Rate at 30%, reflecting that confirmed fraud is a direct financial loss while failures
are more of an operational/CX cost. Both matter, but a single blended score is easier for
leadership to track as one number over time.

**Q5. How do you think about the tradeoff between reducing fraud and maintaining a good
approval rate?**
They pull in opposite directions — the strictest possible fraud rules also decline legitimate
customers, which costs revenue and damages trust. My approach was a tiered rules engine
(Fraud_Risk_Score 0-7) rather than a single hard cutoff: "Clean"/"Low" transactions pass
through untouched, "Medium" gets lighter friction, and only "High/Critical" (which concentrated
confirmed fraud at 11.5% density vs. a 1.16% baseline) gets hard intervention — so the vast
majority of good customers never feel the fraud control at all.

## Power BI (Q6-10)

**Q6. Why did you build a star schema instead of just using one flat table in Power BI?**
A flat table works for small analyses but a star schema (Fact_Transactions + Dim_Date,
Dim_Customer, Dim_Merchant, Dim_Bank) gives Power BI's VertiPaq engine much better compression
and query performance, makes DAX time-intelligence functions like `SAMEPERIODLASTYEAR` work
correctly (they need a proper marked Date table), and keeps the model easier to extend later.

**Q7. Walk me through one DAX measure you wrote and why it's structured that way.**
`Monthly Growth % = DIVIDE([Total Amount] - [Prior Month Amount], [Prior Month Amount])` where
`Prior Month Amount` uses `DATEADD(Dim_Date[Date], -1, MONTH)`. I used `DIVIDE()` instead of a
raw `/` specifically to avoid a divide-by-zero error crashing the visual in a month with zero
prior revenue — `DIVIDE` returns blank instead of an error by default, which is safer for a
dashboard end users interact with directly.

**Q8. What's the difference between a calculated column and a measure, and how did you decide
which to use?**
A calculated column is computed once at data-refresh time and stored per row (good for
row-level logic like `Amount_Tier` bucketing); a measure is computed on the fly in the context
of whatever filters/slicers are active (good for aggregations like `Total Amount`). I used
calculated columns for static categorization (Amount_Tier, Time_of_Day) and measures for
anything that needed to respond to slicers (all the KPIs).

**Q9. How does a drill-through page work, and why use it instead of just adding more visuals
to the main page?**
A drill-through page is a dedicated detail page a user right-clicks into from a specific data
point (e.g., a Customer_ID), which carries the filter context automatically. It keeps the main
executive pages clean and high-level while still letting a power user get to transaction-level
detail on demand — the alternative (cramming a detail table onto the main page) would clutter
an executive's view with data they don't need 95% of the time.

**Q10. Why did you avoid dual-axis charts in this dashboard?**
Dual-axis charts (two different y-scales on one chart) are one of the most common ways to
mislead a viewer, intentionally or not — the visual alignment of two lines implies a
relationship between two measures that may just be an artifact of how each axis was scaled.
Wherever I needed to compare two differently-scaled measures (e.g., transaction count vs.
revenue), I used two separate charts or indexed both to a common base instead.

## Python (Q11-15)

**Q11. Why use pandas' vectorized operations instead of looping over rows for 100,000+
transactions?**
Row-by-row iteration in Python (`.iterrows()`) is orders of magnitude slower than pandas'
vectorized (NumPy-backed) operations because each Python-level loop iteration carries
interpreter overhead, while vectorized operations run in compiled C code across the whole
array at once. My dataset generation script produces 100,000+ rows in a few seconds precisely
because every column is built with `numpy`/`pandas` array operations, never a Python `for` loop
over rows.

**Q12. How did you handle missing values, and why not just drop every row with a null?**
I used a column-appropriate strategy rather than one blanket rule: `Failure_Reason` nulls were
filled with "Not Applicable" (they're legitimately blank for successful transactions, not
missing data); `Age` was imputed with the median *within the same Occupation group* (more
accurate than a global median); `Occupation` used the mode; and `Remaining_Limit` was left as
NaN deliberately since it's genuinely inapplicable to non-credit-card transactions. Dropping
every null row would have destroyed real information for no accuracy gain.

**Q13. How did you detect and treat outliers in transaction amount?**
I used the IQR method, but computed *per merchant category* rather than globally — a ₹50,000
Electronics purchase is normal, but a ₹50,000 Food & Dining purchase is not, so a single global
cap would have either wrongly flagged legitimate Electronics purchases or missed genuine Food &
Dining outliers. I capped at Q3 + 3×IQR (a conservative multiplier) per category to preserve
legitimate high-value transactions while still controlling extreme data-entry-style outliers.

**Q14. What's the difference between `.loc[]` and `.iloc[]` in pandas, and where did you use
each?**
`.loc[]` selects by label/boolean condition, `.iloc[]` selects by integer position. I used
`.loc[]` throughout the cleaning script for conditional updates (e.g.,
`df.loc[neg_mask, "Transaction_Amount"] = ...abs()`) since I was always selecting rows by a
boolean condition, not by numeric position.

**Q15. How would you turn your rule-based fraud flags into inputs for a machine learning
model?**
Each of the 7 rule-based indicators (multiple failures, high value, location mismatch, night
transaction, rapid transactions, multiple devices, cashback abuse) is already a clean binary
feature — I'd feed them alongside raw features (amount, hour, channel) into a supervised
classifier like XGBoost/LightGBM trained on the `Fraud_Flag` label, using the rules-engine
output as a strong prior/baseline to benchmark the ML model's lift against.

## SQL (Q16-20)

**Q16. What's the difference between `RANK()`, `DENSE_RANK()`, and `ROW_NUMBER()`?**
All three assign an ordinal position within a window, but they handle ties differently:
`ROW_NUMBER()` always gives unique sequential numbers even for ties (arbitrarily breaking
them); `RANK()` gives tied rows the same rank but then skips the next rank number(s) (1,1,3);
`DENSE_RANK()` gives tied rows the same rank with no gap afterward (1,1,2). I used `RANK()` for
state rankings where I wanted the gap to reflect "how many states are tied above this one," and
`ROW_NUMBER()` inside a `PARTITION BY` when I needed exactly one row per group (e.g., top
merchant per category).

**Q17. When would you use a CTE instead of a subquery?**
A CTE (`WITH ... AS`) is functionally similar to a subquery but is defined once and can be
referenced multiple times in the outer query, and it makes multi-step logic far more readable
top-to-bottom — I used CTEs for anything with more than one logical step, like computing
monthly revenue in one CTE and then month-over-month growth in the outer query, versus a
one-shot filter which I'd just write as a plain subquery.

**Q18. Explain the difference between `HAVING` and `WHERE`.**
`WHERE` filters rows *before* aggregation; `HAVING` filters groups *after* aggregation. You
can't write `WHERE SUM(transaction_amount) > 500000` because `SUM()` doesn't exist yet at the
row level when `WHERE` runs — that's exactly the pattern I used to find merchants generating
over ₹5,00,000 in revenue, which requires the aggregate to already be computed.

**Q19. Why did you add indexes on `transaction_date`, `customer_id`, and `payment_mode`
specifically?**
I indexed the columns that the query set in `04_analysis_queries.sql` filters or joins on most
frequently — a 100K+ row table without an index on `transaction_date` forces a full sequential
scan for every date-range query, whereas an index lets the planner do a much cheaper index
scan. I also added a composite index on `(transaction_date, transaction_status)` specifically
because that exact filter pair — "successful transactions in a date range" — is the single most
common query pattern in the project.

**Q20. What's the difference between a view and a materialized view, and which did you use?**
A regular view is just a stored query — it re-runs against live data every time it's queried
and always reflects current data, but adds no storage/refresh overhead. A materialized view
physically stores the result and needs periodic refreshing, trading data freshness for query
speed. I used regular views (`vw_successful_transactions`, `vw_monthly_kpis`,
`vw_fraud_watchlist`) since the dataset is static/batch — for a live production system with
heavy dashboard traffic, I'd reconsider materializing `vw_monthly_kpis` on a scheduled refresh.

## Analytics (Q21-25)

**Q21. Walk me through how you'd validate that a data-quality fix (like your UPI casing bug)
actually worked.**
I re-ran the full downstream pipeline (cleaning → EDA → financial analysis) after the fix and
directly checked `df['Payment_Mode'].value_counts()` to confirm "UPI" and "Upi" had collapsed
into a single category — the same validate-by-recomputing discipline I'd apply to any
production data pipeline change, rather than assuming a fix worked just because the code ran
without an error.

**Q22. What is the Pareto principle, and where did you find it in this dataset?**
The Pareto principle (80/20 rule) says a small share of inputs drives a large share of outputs.
I found the top 20% of customers by spend generate 64.5% of total transaction revenue — close
to the classic pattern, and a strong argument for a tiered retention strategy (protecting that
top 20% matters more than broad-based acquisition).

**Q23. How do you distinguish correlation from causation in a finding like "festive months
have higher revenue"?**
I explicitly separated volume from average ticket size: October/November transaction *count* is
55-60% above the year's baseline, but average transaction *value* is only 2.8% higher — so I
can say with more confidence that the festive effect is driven by more people transacting more
often, not that individual purchases somehow got "worth more" in those months. I'd still want a
controlled comparison (e.g., against a similar non-festive high-marketing-spend month) before
attributing the volume increase purely to the calendar.

**Q24. How did you decide which chart type to use for which question, e.g., why bar charts
over pie/donut charts in most of your matplotlib EDA work?**
Bar charts let a viewer compare category lengths on a shared baseline, which the human eye
does very accurately; pie/donut charts require comparing angles or arc lengths, which people
are measurably worse at judging — especially with more than 3-4 categories. I used bar charts
for most category comparisons and reserved donut charts for Power BI's payment-mode share view
specifically because it has a small, fixed set of categories (5) where a donut still reads
cleanly.

**Q25. If leadership asked you to summarize this entire project in 60 seconds, what would you
say?**
"I built a full payments analytics stack on a 100K+ transaction dataset — from data generation
through cleaning, SQL, Python EDA, financial metrics, fraud detection, and a Power BI dashboard.
The headline findings: UPI dominates volume with the best reliability, Net Banking is the
biggest failure-rate problem to fix, fraud is concentrated in Web-channel and night-hour
transactions, and the top 20% of customers drive nearly two-thirds of revenue — so my top three
recommendations are fix Net Banking reliability, add fraud controls specifically on Web
checkout, and build a tiered retention program around that top-20% customer cohort."

## Business (Q26-30)

**Q26. Why does a payments company need both a Finance view and a Risk view of the same data?**
Because they can disagree: a transaction can be great for Finance (high value, high fee
revenue) and terrible for Risk (high fraud probability) simultaneously. Building the dashboard
and financial analysis side-by-side, using the same underlying dataset, forces those two
perspectives to reconcile on one number set instead of each team working from their own
spreadsheet with different definitions of "revenue" or "risk."

**Q27. How would you prioritize the 26 recommendations you generated if you could only execute
3 this quarter?**
I'd prioritize by (impact × feasibility): (1) fix Net Banking's 13.42% failure rate since it's
a clear, measurable, engineering-fixable problem with direct revenue impact; (2) add step-up
authentication on Web-channel checkouts given its 1.46% fraud rate is the clearest fraud-risk
gap; (3) build the tiered loyalty program around the ₹74,804 top-1% CLV threshold, since
protecting the customers who already drive 64.5% of revenue has the highest reward-to-effort
ratio of any growth initiative.

**Q28. How do you measure whether a business recommendation actually worked after it's
implemented?**
Every recommendation in this project is tied to a specific, currently-measured metric (Net
Banking failure rate, Web-channel fraud rate, top-20%-customer revenue share) — so the
follow-up is straightforward: re-run the same SQL view / Power BI measure after the change and
compare. I'd also want a pre-registered target (e.g., "cut Net Banking failure rate from 13.4%
to under 10% within one quarter") rather than declaring success on any movement in the right
direction.

**Q29. What's the business risk of over-indexing on fraud prevention?**
Aggressive fraud rules increase false declines — legitimate customers get blocked, which costs
revenue directly and damages trust/retention indirectly (a customer declined twice may just
switch to a competitor app). That's exactly why I built a tiered Fraud_Risk_Level rather than
one strict cutoff — only the smallest, highest-confidence "High/Critical" tier (0.37% of
transactions) gets hard intervention.

**Q30. How would this analysis differ if you were advising a card network (like Visa/
Mastercard) versus a single wallet app (like PhonePe)?**
A card network sits above many issuing/acquiring banks, so their version of this analysis would
weight issuer-level decline codes and cross-bank interchange economics much more heavily than a
single wallet app would — a wallet app cares more about its own UPI/wallet rail reliability and
its own customer retention, while a card network's "customer" is really the issuing bank, and
its KPIs center on authorization rate and network volume across all of them.

## FinTech (Q31-35)

**Q31. What is UPI and why does it dominate India's payment volume?**
UPI (Unified Payments Interface) is India's real-time, interoperable payment rails system built
by NPCI, allowing instant bank-to-bank transfers via a simple ID (like a phone number or VPA)
without sharing account details. It dominates because it's free for consumers, works across
every bank and app, and requires no card — matching this project's finding that UPI carries
58.0% of transaction volume with the lowest failure rate of any mode (6.06%).

**Q32. What's the difference between an issuing bank and an acquiring bank?**
The issuing bank issued the customer's card/account (e.g., the customer's own bank); the
acquiring bank is the merchant's bank that receives the payment on the merchant's behalf. A
"Card Declined by Issuer" failure — the top failure reason in this dataset — specifically means
the *customer's own bank* blocked the transaction, not the merchant or the payment platform,
which matters for who a company escalates the fix to.

**Q33. What regulatory bodies govern digital payments in India, and why does that matter for
this kind of analysis?**
The Reserve Bank of India (RBI) and the National Payments Corporation of India (NPCI, which
operates UPI) are the primary bodies. They matter directly to this project's fraud analysis: a
real fraud-exposure number like the ₹26.1 lakh figure I calculated isn't just an internal KPI —
it's the kind of number that would feed into RBI-mandated fraud reporting and PCI-DSS
compliance obligations for a real payments company.

**Q34. What is interchange/merchant discount rate (MDR), and how does it relate to the
"revenue" figures in this project?**
MDR is the fee a merchant pays (split between the acquiring bank, card network, and sometimes
the issuer) on every card transaction, and interchange is the portion that goes to the issuing
bank. In this project, "Transaction_Amount" represents gross transaction value flowing through
the platform, not the platform's own fee revenue — a real deployment would layer an MDR%
assumption on top of transaction value to get to actual company revenue, which I flagged
explicitly as a modeling simplification.

**Q35. Why do FinTechs give cashback/rewards at all, given it's a direct cost?**
Cashback is a customer-acquisition and retention lever, not just a discount — it increases
transaction frequency and payment-mode stickiness (a customer who earns cashback on your app is
less likely to switch), and it's cheap relative to paid acquisition channels when the ROI is
strong, as I found here (~177x return on cashback spend, at just 0.56% of revenue).

## Fraud Detection (Q36-40)

**Q36. Why use a rules-based fraud engine instead of jumping straight to machine learning?**
Rules are transparent, explainable, and auditable — a compliance team or regulator can look at
"transaction flagged because: night-hour + location mismatch + high value" and understand
exactly why, which is much harder with a black-box ML model. Rules are also faster to ship and
don't require a large labeled fraud dataset to train on. I explicitly framed the rules engine
as the sensible first step, with ML as the natural next iteration once there's enough labeled
outcome data.

**Q37. How did you validate that your fraud rules actually work, rather than just seeming
reasonable?**
I cross-checked the rule-based Fraud_Risk_Level against the dataset's ground-truth Fraud_Flag:
transactions scored "High/Critical" (3+ triggered indicators) showed an 11.5% confirmed-fraud
rate versus a 1.16% population baseline — roughly a 10x lift. That concentration is the
validation; if flagged transactions weren't meaningfully more likely to be real fraud, the
rules would need to be redesigned before ever using them operationally.

**Q38. What is a false positive in fraud detection, and why does it matter commercially?**
A false positive is a legitimate transaction incorrectly flagged/blocked as fraud. It matters
because every false positive is a real customer being inconvenienced or a real sale being lost
— which is why I calibrated the risk tiers so only the smallest, most-concentrated tier
(0.37% of transactions) triggers hard intervention, keeping the false-positive blast radius
small even though the underlying indicators (like location mismatch, at 10.3% of transactions
alone) are individually too common to act on in isolation.

**Q39. Explain "velocity" as a fraud signal and how you implemented it.**
Velocity means the rate/frequency of transactions in a short window — legitimate customers
rarely transact many times within the same hour, so a burst of activity suggests automation or
a compromised credential being used rapidly before detection. I implemented it by grouping on
`(Customer_ID, Transaction_Date, Transaction_Hour)` and flagging any group with 4+ transactions
— which required me to specifically inject realistic burst patterns into the synthetic data
generator, since fully independent random transaction timestamps almost never collide by chance.

**Q40. What other fraud signals would you add if you had more data than this project
provides?**
IP address / device fingerprint history, failed-login attempts prior to the transaction, the
merchant's own historical fraud/chargeback rate, and cross-customer graph features (e.g., is
this shipping address linked to multiple otherwise-unrelated accounts) — all standard signals
in production fraud systems that go beyond what a single transaction record can show on its own.

## Dashboard Design (Q41-45)

**Q41. How did you decide what goes on the Page 1 "Executive Overview" versus deeper pages?**
Page 1 answers the questions a busy executive asks in the first 10 seconds — total volume,
revenue, success rate, fraud rate, and the trend line — using only cards, one line chart, one
donut, and a map. Anything requiring exploration (merchant drill-down, customer segmentation,
detailed fraud investigation) moved to dedicated pages so Page 1 never gets cluttered with
detail most viewers won't need on a first look.

**Q42. Why use a waterfall chart specifically for the "Total → Failed → Fraud → Net" bridge?**
A waterfall chart is purpose-built to show how a starting total is reduced (or increased) by a
sequence of factors — exactly the "bridge" logic of total transactions minus failures minus
fraud equals net clean transactions. A bar or line chart could show each number individually
but wouldn't visually communicate the *cumulative subtraction* the way a waterfall does.

**Q43. What's the purpose of a Key Influencers visual, and what did you configure it to
analyze?**
Key Influencers automatically runs a statistical analysis (similar to a simplified logistic
regression) to surface which categorical factors most affect a target outcome, without the
viewer needing to write any code. I configured it to analyze `Fraud_Flag = Yes`, explained by
Payment_Mode, Device_Type, Channel, Time_of_Day, Amount_Tier, Segment, and State — letting a
risk analyst self-serve "what drives fraud" without needing a data scientist to run a model for
them.

**Q44. How do bookmarks improve a dashboard versus just adding more visuals?**
Bookmarks let one visual "become" a different view (e.g., toggling the same bar chart between
Age_Group and Income_Group) via a button, rather than permanently showing two charts side by
side that compete for screen space. It keeps the page visually clean while still giving the
viewer the flexibility to explore both cuts of the data.

**Q45. Why did you specify a fixed, validated color palette instead of using Power BI's
default theme?**
Consistent, deliberately-chosen colors make a dashboard easier to read and more trustworthy —
reserving status colors (green/amber/red) exclusively for success/warning/critical states so
they're never confused with a generic category color, and keeping the same categorical hue
order across every chart so "UPI is always blue" throughout the whole dashboard rather than
color meaning shifting page to page.

## Case Study Questions (Q46-50)

**Q46. A merchant complains their payment success rate is way below the platform average.
How would you investigate?**
I'd start by filtering the transactions table to that merchant and comparing their failure
rate and failure-reason breakdown against the platform-wide numbers (13.42% Net Banking vs.
6.06% UPI, in this project's data) — if their customer base skews toward a higher-failure
payment mode or a specific bank, that's a strong lead. I'd also check for a specific time
window (a spike suggests an infrastructure incident) versus a chronic elevated rate (suggests a
structural mismatch, like the merchant only accepting a high-failure payment mode).

**Q47. Leadership wants to increase revenue 15% next quarter without increasing fraud losses.
What would you propose?**
Based on this project's findings, I'd propose: (1) a targeted push in the lowest-revenue states
(Assam, Jharkhand, Odisha) where there's clear headroom rather than fighting for share in
already-saturated Maharashtra/Karnataka; (2) deepen the top-3 Electronics merchant partnerships
that already anchor category revenue; (3) increase cashback specifically in underperforming
segments given the ~177x ROI — all growth levers that don't touch the fraud-risk surface
(Web-channel, night-hour transactions) at all, so fraud exposure isn't mechanically increased
by the growth push.

**Q48. You notice a sudden spike in "Card Declined by Issuer" failures for one specific bank
starting yesterday. Walk me through your response.**
First, I'd confirm it's real and not a data artifact — check if it's isolated to that bank or
platform-wide, and whether transaction volume for that bank also changed. If it's isolated and
sudden, that points to an issuer-side change (a new fraud rule, a technical incident on their
end) rather than anything in our own platform — I'd escalate directly to that bank's technical/
partnership contact with the specific timestamp and transaction volume, while flagging it to
the risk team in case it's coinciding with a fraud attack that triggered the issuer's own
defenses.

**Q49. How would you explain this project's fraud detection approach to a non-technical
board member in two sentences?**
"We built seven simple red-flags — like a payment happening at 3 AM, from a new device, or in
a different state than the customer usually shops in — and any transaction triggering several
of these at once gets pulled aside for a closer look before it goes through. We tested this
against transactions we already knew were fraudulent, and found the flagged group was about 10
times more likely to be real fraud than a random transaction — so the system is doing its job
without slowing down the 99.6% of transactions that are perfectly normal."

**Q50. If you had to defend the use of a synthetic dataset for this analysis in an interview,
what would you say?**
I'd say the synthetic dataset was a deliberate choice, not a limitation: real transaction data
carries serious PII/compliance constraints that would make it impossible to publish this project
publicly, whereas a carefully-designed synthetic dataset — with real Indian bank names, cities,
realistic seasonality, and deliberately-injected fraud/failure correlations — lets me
demonstrate the full analytical methodology end-to-end without any privacy risk. The techniques
(cleaning, SQL, fraud rule design, financial metrics) transfer directly to a real dataset; only
the specific numbers would change.

---
*Next: [Step 13 — Presentation Outline](Presentation_Outline.md)*
