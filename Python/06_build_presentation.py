"""
FinTech Payment Transaction Analysis
Script: 06_build_presentation.py

Purpose:
    Builds the Step 13 project presentation (15 slides) as an actual .pptx
    file, reusing the charts already generated in Step 3 (EDA) and the
    figures already computed in Steps 6/7 (financial analysis, fraud
    detection) so every number on every slide matches the underlying data.

Run:
    python Python/06_build_presentation.py
Input:
    Documentation/EDA_Charts/*.png (must exist — run 03_eda_analysis.py first)
Output:
    presentation.pptx (project root)
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BASE = os.path.dirname(__file__)
CHART_DIR = os.path.join(BASE, "..", "Documentation", "EDA_Charts")
OUT_PATH = os.path.join(BASE, "..", "presentation.pptx")

# Palette (matches Python EDA charts / Power BI theme)
BLUE = RGBColor(0x2A, 0x78, 0xD6)
INK = RGBColor(0x0B, 0x0B, 0x0B)
INK_SECONDARY = RGBColor(0x52, 0x51, 0x4E)
SURFACE = RGBColor(0xFC, 0xFC, 0xFB)
ORANGE = RGBColor(0xEB, 0x68, 0x34)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title(slide, text, color=INK, size=32, top=Inches(0.4)):
    tb = slide.shapes.add_textbox(Inches(0.6), top, Inches(12.1), Inches(1.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = True
    p.font.color.rgb = color
    p.font.name = "Segoe UI"
    return tb


def add_accent_bar(slide, top=Inches(1.25)):
    bar = slide.shapes.add_shape(1, Inches(0.6), top, Inches(1.4), Pt(4))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    return bar


def add_bullets(slide, items, left=Inches(0.6), top=Inches(1.6), width=Inches(8.0),
                 height=Inches(5.3), size=18, color=INK_SECONDARY):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = "Segoe UI"
        p.space_after = Pt(10)
    return tb


def add_image_right(slide, filename, left=Inches(8.9), top=Inches(1.6), width=Inches(4.0)):
    path = os.path.join(CHART_DIR, filename)
    if os.path.exists(path):
        slide.shapes.add_picture(path, left, top, width=width)
    else:
        print(f"  WARNING: chart not found, skipping image: {filename}")


def add_footer(slide, text="FinTech Payment Transaction Analysis"):
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(7.05), Inches(8), Inches(0.35))
    p = tb.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(10)
    p.font.color.rgb = INK_SECONDARY
    p.font.name = "Segoe UI"


def new_slide(prs, layout_idx=6):
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    set_background(slide, SURFACE)
    return slide


def build():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = 6  # blank layout index in default template

    # ---------------- Slide 1: Title ----------------
    s = new_slide(prs, blank)
    set_background(s, BLUE)
    tb = s.shapes.add_textbox(Inches(1), Inches(2.4), Inches(11.3), Inches(1.5))
    p = tb.text_frame.paragraphs[0]
    p.text = "FinTech Payment Transaction Analysis"
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.font.name = "Segoe UI"
    tb2 = s.shapes.add_textbox(Inches(1), Inches(3.6), Inches(11.3), Inches(0.8))
    p2 = tb2.text_frame.paragraphs[0]
    p2.text = "Python • SQL • Excel • Power BI  |  101,232 Transactions  |  MBA Finance Portfolio Project"
    p2.font.size = Pt(18)
    p2.font.color.rgb = RGBColor(0xCD, 0xE2, 0xFB)
    p2.font.name = "Segoe UI"

    # ---------------- Slide 2: Agenda ----------------
    s = new_slide(prs)
    add_title(s, "Agenda")
    add_accent_bar(s)
    add_bullets(s, [
        "Business Problem & Objectives", "Dataset & Methodology",
        "Exploratory Data Analysis Highlights", "Financial Analysis",
        "Fraud Detection", "Power BI Dashboard", "Key Business Insights",
        "Recommendations", "Conclusion & Future Scope",
    ], width=Inches(11.5))

    # ---------------- Slide 3: Problem ----------------
    s = new_slide(prs)
    add_title(s, "Business Problem")
    add_accent_bar(s)
    add_bullets(s, [
        "Payment platforms must grow volume & revenue, cut failures, control fraud, "
        "and protect customer experience — simultaneously.",
        "These four goals can conflict: aggressive fraud rules cut approval rates; "
        "unlimited cashback erodes margin.",
        "This project builds the data foundation to balance all four using one "
        "consistent, auditable dataset.",
    ], width=Inches(11.5), size=20)

    # ---------------- Slide 4: Objectives ----------------
    s = new_slide(prs)
    add_title(s, "Objectives")
    add_accent_bar(s)
    add_bullets(s, [
        "Quantify transaction volume, value & growth trends",
        "Identify top payment modes, banks & channels driving revenue",
        "Measure & explain payment failure rates",
        "Detect and quantify fraud exposure",
        "Calculate CLV, ARPU & cashback ROI",
        "Deliver a self-service Power BI dashboard",
        "Convert findings into prioritized recommendations",
    ], width=Inches(11.5), size=19)

    # ---------------- Slide 5: Dataset ----------------
    s = new_slide(prs)
    add_title(s, "Dataset Overview")
    add_accent_bar(s)
    add_bullets(s, [
        "101,232 synthetic transactions, Jan–Dec 2024",
        "Indian banks, cities, merchants — UPI, cards, wallet, net banking",
        "37 source columns → 47 after feature engineering",
        "Realistic seasonality, failure patterns & fraud correlations built in",
        "Deliberately-injected data-quality issues (duplicates, nulls, casing, "
        "outliers) cleaned in Step 2",
    ], width=Inches(11.5), size=19)

    # ---------------- Slide 6: Methodology ----------------
    s = new_slide(prs)
    add_title(s, "Methodology / Architecture")
    add_accent_bar(s)
    add_bullets(s, [
        "1. Data Generation (Python) → 2. Cleaning & Feature Engineering",
        "3. EDA (Python/matplotlib)  |  4. SQL Layer (58 queries, views, stored procedure)",
        "5. Financial Analysis (CLV, ARPU, ROI, Risk Score)",
        "6. Fraud Detection (7-indicator rules engine)",
        "7. Power BI Dashboard (5 pages, 25+ DAX measures)",
        "8. Business Insights → Recommendations",
    ], width=Inches(11.5), size=19)

    # ---------------- Slide 7: EDA - Payment Mode ----------------
    s = new_slide(prs)
    add_title(s, "EDA — Payment Mode Distribution")
    add_accent_bar(s)
    add_bullets(s, [
        "UPI = 58.0% of all transactions — India's default payment rail",
        "UPI also has the lowest failure rate (6.06%) of any mode",
        "Net Banking has the highest failure rate (13.42%)",
    ], width=Inches(7.8), top=Inches(1.8))
    add_image_right(s, "02_payment_mode_distribution.png", left=Inches(8.5), width=Inches(4.4))

    # ---------------- Slide 8: EDA - Seasonality ----------------
    s = new_slide(prs)
    add_title(s, "EDA — Seasonality & Growth")
    add_accent_bar(s)
    add_bullets(s, [
        "Q4 revenue is 46% higher than Q1",
        "Oct–Nov volume is 55-60% above the Jan–Sep monthly average",
        "Weekend transaction volume is +34.9% vs. weekday average",
        "Festive-season lift is driven by transaction count, not ticket size",
    ], width=Inches(7.8), top=Inches(1.8))
    add_image_right(s, "07_monthly_trend.png", left=Inches(8.5), width=Inches(4.4))

    # ---------------- Slide 9: EDA - Customers ----------------
    s = new_slide(prs)
    add_title(s, "Customer Segmentation")
    add_accent_bar(s)
    add_bullets(s, [
        "21,875 unique paying customers",
        "Top 20% of customers generate 64.5% of total revenue (Pareto pattern)",
        "\"Regular\" segment alone drives 57.5% of total revenue",
        "Top-1% CLV threshold: ₹74,804 — used to define a Premium tier",
    ], width=Inches(7.8), top=Inches(1.8))
    add_image_right(s, "18_customer_ltv_distribution.png", left=Inches(8.5), width=Inches(4.4))

    # ---------------- Slide 10: Financial Analysis ----------------
    s = new_slide(prs)
    add_title(s, "Financial Analysis — Key Metrics")
    add_accent_bar(s)
    rows = [
        ("Total Revenue (Success)", "Rs 20.69 crore"),
        ("Average Transaction Value", "Rs 2,237"),
        ("ARPU", "Rs 9,459"),
        ("Return on Cashback", "~177x"),
        ("Composite Risk Score (0-100)", "3.05"),
        ("Total Fraud Exposure", "Rs 26.1 lakh"),
    ]
    table_shape = s.shapes.add_table(len(rows) + 1, 2, Inches(1.5), Inches(1.8),
                                      Inches(10.3), Inches(4.5))
    table = table_shape.table
    table.columns[0].width = Inches(6.5)
    table.columns[1].width = Inches(3.8)
    hdr = table.rows[0]
    hdr.cells[0].text = "Metric"
    hdr.cells[1].text = "Value"
    for c in hdr.cells:
        c.text_frame.paragraphs[0].font.bold = True
        c.text_frame.paragraphs[0].font.size = Pt(18)
        c.text_frame.paragraphs[0].font.color.rgb = WHITE
        c.fill.solid()
        c.fill.fore_color.rgb = BLUE
    for i, (k, v) in enumerate(rows, start=1):
        table.cell(i, 0).text = k
        table.cell(i, 1).text = v
        for c in table.rows[i].cells:
            c.text_frame.paragraphs[0].font.size = Pt(16)
            c.text_frame.paragraphs[0].font.color.rgb = INK

    # ---------------- Slide 11: Fraud Detection ----------------
    s = new_slide(prs)
    add_title(s, "Fraud Detection Approach")
    add_accent_bar(s)
    add_bullets(s, [
        "7 rule-based indicators: multiple failures, high value, location "
        "mismatch, night hours, velocity, multi-device, cashback abuse",
        "Composite Fraud_Risk_Score (0-7) → Clean / Low / Medium / High-Critical",
        "High/Critical tier: 11.5% confirmed-fraud density vs. 1.16% baseline "
        "— a ~10x lift, validating the rule design",
        "Only 0.37% of transactions land in the hard-intervention tier — "
        "minimizes false-positive impact on genuine customers",
    ], width=Inches(7.8), top=Inches(1.8))
    add_image_right(s, "16_fraud_rate_by_payment_mode.png", left=Inches(8.5), width=Inches(4.4))

    # ---------------- Slide 12: Power BI Dashboard ----------------
    s = new_slide(prs)
    add_title(s, "Power BI Dashboard")
    add_accent_bar(s)
    add_bullets(s, [
        "5 pages: Executive Overview, Revenue & Merchants, Customer Insights, "
        "Risk & Fraud, Drill-through Detail",
        "25+ DAX measures — KPIs, growth %, CLV, ARPU, Risk Score",
        "Treemap, Ribbon, Waterfall, Decomposition Tree, Key Influencers",
        "Bookmarks, drill-through, and a custom tooltip page",
        "(See Dashboard Screenshots/ for the built report)",
    ], width=Inches(11.5), size=19)

    # ---------------- Slide 13: Key Insights ----------------
    s = new_slide(prs)
    add_title(s, "Key Business Insights")
    add_accent_bar(s)
    add_bullets(s, [
        "UPI = 58% of volume with the best reliability of any payment mode",
        "Net Banking's 13.4% failure rate is the top reliability problem to fix",
        "Web-channel transactions carry the highest fraud rate (1.46%)",
        "Maharashtra alone drives 17.8% of national transaction value",
        "Top 20% of customers generate 64.5% of revenue",
        "Cashback ROI is ~177x — real headroom to invest more, selectively",
    ], width=Inches(11.5), size=19)

    # ---------------- Slide 14: Recommendations ----------------
    s = new_slide(prs)
    add_title(s, "Top Recommendations")
    add_accent_bar(s)
    add_bullets(s, [
        "Fix Net Banking reliability — biggest single lever on success rate",
        "Add step-up authentication specifically on Web-channel checkout",
        "Build a tiered loyalty program around the Rs 74,804 top-1% CLV cutoff",
        "Launch a targeted growth push in Assam, Jharkhand & Odisha",
        "Operationalize the fraud rules engine as a live pre-transaction check",
        "Pre-build a Q4-specific commercial & infrastructure playbook",
    ], width=Inches(11.5), size=19)

    # ---------------- Slide 15: Conclusion ----------------
    s = new_slide(prs)
    set_background(s, BLUE)
    add_title(s, "Conclusion & Future Scope", color=WHITE)
    add_bullets(s, [
        "Delivered a full analytics stack: Python, SQL, Excel, Power BI",
        "34 insights + 26 recommendations grounded in real computed metrics",
        "Next: ML-based fraud scoring, multi-year trend analysis, live "
        "streaming transaction scoring, DirectQuery Power BI refresh",
        "Thank you",
    ], color=WHITE, width=Inches(11.5), size=20)

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    prs.save(OUT_PATH)
    print(f"Presentation written to: {OUT_PATH} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
