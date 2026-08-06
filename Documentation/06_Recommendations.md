# Step 9 — Business Recommendations

Each recommendation is tied directly to one or more insights in
[05_Business_Insights.md](05_Business_Insights.md), grouped by business objective, with a
priority and expected impact.

---

## A. Reduce Fraud

**1. Deploy step-up authentication (OTP + biometric) on Web-channel checkouts.**
Web transactions show a 1.46% fraud rate vs. 0.90% on QR Code (Insight 28) — the single
clearest channel-risk gap in the data. *Priority: High. Expected impact: directly targets the
highest-risk channel without friction on the lowest-risk one.*

**2. Apply a night-hour risk multiplier (12 AM-5 AM) in the real-time scoring engine.**
Night transactions run a 1.52% fraud rate vs. 1.16% overall (Insight 30). *Priority: High.*

**3. Add enhanced verification for "New" segment customers in their first 30 days.**
New customers show a 1.37% fraud rate vs. 1.03% for Regular customers (Insight 27) — a
targeted onboarding friction (device binding, delayed high-value transaction limits) reduces
early-lifecycle fraud without penalizing loyal customers.

**4. Prioritize desktop/browser fraud tooling (device fingerprinting, bot detection).**
Desktop shows the highest device-level fraud rate at 1.32% (Insight 29), reinforcing the Web-
channel finding in Recommendation 1.

**5. Operationalize the 7-indicator rules engine from Step 7 as a live pre-transaction check.**
The engine concentrates confirmed fraud at 11.5% density in the High/Critical band vs. a 1.16%
population baseline — a ~10x lift that justifies routing High/Critical-scored transactions to
manual review or auto-hold before settlement.

**6. Escalate joint fraud reviews with issuing banks around "Card Declined by Issuer" cases.**
It's the single largest failure reason (1,142 cases, Insight 31); a meaningful share likely
overlaps with the platform's own fraud holds and issuer-side blocks — reconciling both sides
will reduce false declines that currently look identical to fraud prevention successes.

## B. Increase Revenue

**7. Launch a dedicated growth push in Assam, Jharkhand, and Odisha.**
These are the three lowest-revenue states (Insight 9); even a modest merchant-acceptance and
awareness campaign could meaningfully lift the ~8x revenue gap versus top states (Insight 8).

**8. Deepen Electronics-category merchant partnerships.**
Electronics is the top revenue category (₹3.87 crore) and the top 3 merchants overall are all
Electronics retailers (Insights 10-11) — negotiate preferred settlement/promotional placement
with Croma, Apple Store India, and Samsung Store specifically.

**9. Build a Q4-specific commercial playbook.**
Q4 revenue is 46% above Q1 (Insight 14) and October/November volume is 55-60% above the rest-
of-year average (Insight 13) — pre-negotiate merchant promotions, increase customer support
staffing, and pre-stage infrastructure capacity ahead of October rather than reacting to it.

**10. Test an incremental cashback increase in underperforming states.**
Return on Cashback is ~177x (Insight 24) with cashback at just 0.56% of revenue (Insight 23) —
there is clear headroom to test higher cashback specifically in the low-revenue states from
Recommendation 7, measured via a proper control-group experiment (not just before/after).

**11. Prioritize Regular-segment retention spend over broad-based New-customer acquisition.**
The Regular segment alone drives 57.5% of revenue (Insight 26) — a modest improvement in
Regular-segment retention has a larger revenue impact than an equivalent percentage
improvement in new-customer acquisition.

## C. Improve Customer Retention

**12. Build a tiered loyalty program anchored on the ₹74,804 top-1% CLV threshold (Insight
34).** Use it as the entry criterion for a "Platinum" relationship-management tier with a
dedicated support line and preferential cashback rates.

**13. Launch a win-back campaign for Dormant-Reactivated customers before they churn again.**
This segment contributes only 8.1% of revenue (Insight 26) despite being a "reactivated" pool —
targeted, time-boxed offers can convert more of them into the higher-value Regular segment.

**14. Instrument and track a formal Net Revenue Retention (NRR) metric by segment.**
Given the Pareto concentration (top 20% of customers = 64.5% of revenue, Insight 25), losing
even a small number of top-decile customers has outsized P&L impact — NRR by segment should be
a standing finance/growth KPI, not just a one-off analysis.

## D. Increase Payment Success Rate

**15. Investigate and fix Net Banking's 13.42% failure rate as the top reliability priority.**
It's more than double UPI's 6.06% failure rate (Insight 2-3) despite carrying meaningful
volume (8.1% of transactions) — even a partial fix (e.g., smarter bank-server-down retry
routing) measurably lifts the platform-wide 91.37% success rate (Insight 4).

**16. Implement smart retry/routing logic for "Bank Server Down" and "Merchant Server Timeout"
failures.** These two reasons together account for ~1,881 failed transactions (Insight 31) and
are, unlike issuer declines, largely infrastructure-side and directly fixable via failover
routing to a backup payment service provider.

**17. Set a target to close the gap to best-in-class ~97-98% success rates (Insight 4).**
Frame this as a formal OKR for the payments engineering team with monthly tracking via the
`vw_monthly_kpis` SQL view / Power BI Executive Overview page.

## E. Improve Customer Experience

**18. Make all new product and UX investment mobile-first by default.**
71.7% of transactions occur on Mobile devices (Insight 19) and Android outnumbers iOS roughly
3:1 (Insight 20) — Android performance and crash-rate monitoring should be a standing
engineering priority, not an afterthought.

**19. Simplify authentication friction for QR Code payments — it's already the platform's
safest channel (0.90% fraud rate, Insight 28) — while concentrating security UX investment on
Web checkout, where the friction-to-risk tradeoff is justified.**

**20. Proactively communicate planned maintenance/capacity windows given flat weekend
reliability.** Since failure rates don't meaningfully worsen on weekends (7.55% vs 7.44%,
Insight 33), current infrastructure handles peak load well — this is a positive to publicize
in reliability/SLA communications to enterprise merchant partners.

## F. Optimize Cashback

**21. Move from flat-rate to segment-targeted cashback allocation.**
With ROI this strong (~177x, Insight 24) and total spend this modest (0.56% of revenue,
Insight 23), a blanket "spend less on cashback" instinct would be the wrong reaction —
instead, reallocate the existing budget toward New-customer retention and underperforming-
state growth (Recommendations 3, 7, 10) rather than simply cutting it.

**22. Set up cashback-abuse monitoring as a standing control, not a one-off analysis.**
The Step 7 "High Cashback Abuse" indicator (cashback-to-amount ratio above the 99th percentile)
flagged 925 transactions — operationalize this as a recurring weekly report to the risk team.

## G. Increase Merchant Onboarding

**23. Target merchant acquisition in underrepresented categories.**
Entertainment (₹52L) and Healthcare (₹58L) are the two lowest-revenue merchant categories —
evaluate whether this reflects genuine low demand or simply thin merchant coverage worth
expanding.

**24. Use the top-10-merchant concentration as a cross-sell hook for private-bank co-branded
card partnerships.** Private banks already out-transact public banks 54:46 (Insight 22) —
bundling a co-branded card with Croma/Apple Store India/Samsung Store (Insight 11) is a
natural next commercial conversation.

## H. Improve Payment Infrastructure

**25. Prioritize infrastructure spend by traffic pattern, not flat capacity.**
Given the +34.9% weekend volume uplift (Insight 12) and 55-60% festive-season volume uplift
(Insight 13), infrastructure auto-scaling policies should be tuned to these two specific,
recurring, predictable peaks rather than a single flat provisioning baseline.

**26. Establish a standing "issuer reconciliation" pipeline with the top banks.**
State Bank of India alone represents ₹4.16 crore of volume (Insight 21) — a single-digit
percentage improvement in SBI-linked authorization/decline handling has an outsized platform-
wide impact given its share.

---
*Next: [Step 10 — Resume Section](07_Resume_Section.md)*
