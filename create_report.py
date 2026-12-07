import os
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image,
    PageBreak, Table, TableStyle
)

# Load cleaned data
df = pd.read_csv("data/clean_data.csv")

# Convert important columns to numeric
df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
df["days_to_pay"] = pd.to_numeric(df["days_to_pay"], errors="coerce")

# Standardize missing labels
df["expense_category"] = df["expense_category"].fillna("Unknown")
df["vendor"] = df["vendor"].fillna("Unknown")

# Calculate total spending
total_spending = df["amount"].sum()
record_count = len(df)

# Question 1: Expense categories
category_spending = (
    df.groupby("expense_category")["amount"]
    .sum()
    .sort_values(ascending=False)
)

top_category = category_spending.index[0]
top_category_amount = category_spending.iloc[0]
top_category_share = (
    top_category_amount / total_spending * 100
    if total_spending else 0
)

# Question 2: Vendor spending
vendor_spending = (
    df.groupby("vendor")["amount"]
    .sum()
    .sort_values(ascending=False)
)

top_vendor = vendor_spending.index[0]
top_vendor_amount = vendor_spending.iloc[0]
top_vendor_share = (
    top_vendor_amount / total_spending * 100
    if total_spending else 0
)

top_10_share = (
    vendor_spending.head(10).sum() / total_spending * 100
    if total_spending else 0
)

# Question 3: Late payments by payment terms
terms_days = {
    "Net 15": 15,
    "Net 30": 30,
    "Net 60": 60
}

df["expected_days"] = df["payment_terms"].map(terms_days)

valid_payments = df[
    df["days_to_pay"].notna()
    & df["expected_days"].notna()
    & (df["days_to_pay"] >= 0)
    & (df["days_to_pay"] < 9999)
].copy()

valid_payments["late_payment"] = (
    valid_payments["days_to_pay"] > valid_payments["expected_days"]
)

late_summary = (
    valid_payments.groupby("payment_terms")
    .agg(
        invoices=("late_payment", "count"),
        late_invoices=("late_payment", "sum"),
        late_rate=("late_payment", "mean")
    )
)

late_summary["late_rate"] *= 100
late_summary = late_summary.reindex(["Net 15", "Net 30", "Net 60"])
late_summary = late_summary.dropna(subset=["late_rate"])

if len(late_summary):
    highest_late_term = late_summary["late_rate"].idxmax()
    highest_late_rate = late_summary.loc[highest_late_term, "late_rate"]
else:
    highest_late_term = "Unavailable"
    highest_late_rate = 0

# Report setup
os.makedirs("reports", exist_ok=True)

doc = SimpleDocTemplate(
    "reports/capstone_report.pdf",
    pagesize=letter,
    rightMargin=0.6 * inch,
    leftMargin=0.6 * inch,
    topMargin=0.45 * inch,
    bottomMargin=0.5 * inch
)

styles = getSampleStyleSheet()

title_style = ParagraphStyle(
    "ReportTitle",
    parent=styles["Title"],
    fontSize=19,
    leading=22,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#183153"),
    spaceAfter=5
)

subtitle_style = ParagraphStyle(
    "Subtitle",
    parent=styles["Normal"],
    fontSize=9,
    leading=12,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#555555"),
    spaceAfter=10
)

heading_style = ParagraphStyle(
    "QuestionHeading",
    parent=styles["Heading2"],
    fontSize=12,
    leading=14,
    textColor=colors.HexColor("#183153"),
    spaceBefore=5,
    spaceAfter=4
)

body_style = ParagraphStyle(
    "ReportBody",
    parent=styles["BodyText"],
    fontSize=9,
    leading=12,
    spaceAfter=5
)

small_style = ParagraphStyle(
    "SmallText",
    parent=styles["BodyText"],
    fontSize=8,
    leading=10
)

def add_chart(story, filename, max_height=2.0):
    path = os.path.join("charts", filename)
    if os.path.exists(path):
        chart = Image(path)
        ratio = chart.imageHeight / chart.imageWidth
        chart.drawWidth = 6.4 * inch
        chart.drawHeight = chart.drawWidth * ratio
        if chart.drawHeight > max_height * inch:
            chart.drawHeight = max_height * inch
            chart.drawWidth = chart.drawHeight / ratio
        story.append(chart)
    else:
        story.append(Paragraph(
            f"Chart not found: {filename}",
            small_style
        ))

story = []

# Title and dataset overview
story.append(Paragraph("Accounts Payable Analysis", title_style))
story.append(Paragraph(
    "ISM 2411 Capstone Project | Business Questions and Findings",
    subtitle_style
))

story.append(Paragraph(
    f"This report analyzes {record_count:,} cleaned invoice records. "
    f"Total net spending represented in the dataset was "
    f"${total_spending:,.2f}. Negative amounts were retained as "
    f"possible vendor credits or adjustments.",
    body_style
))

# Question 1
story.append(Paragraph(
    "1. Which expense categories account for the largest share of company spending?",
    heading_style
))

story.append(Paragraph(
    f"The highest-spending expense category was <b>{top_category}</b>, "
    f"with ${top_category_amount:,.2f} in net spending. This represents "
    f"{top_category_share:.1f}% of total net spending. This finding helps "
    f"management identify which expense areas have the greatest financial impact.",
    body_style
))

add_chart(story, "chart1_expense_categories.png", 2.0)
story.append(Spacer(1, 7))

# Question 2
story.append(Paragraph(
    "2. Which vendors receive the most money, and how concentrated is company spending?",
    heading_style
))

story.append(Paragraph(
    f"The vendor receiving the most net spending was <b>{top_vendor}</b>, "
    f"at ${top_vendor_amount:,.2f}, or {top_vendor_share:.1f}% of total "
    f"net spending. The ten highest-spending vendors together represented "
    f"{top_10_share:.1f}% of total net spending. Vendor concentration is "
    f"important because it helps management understand how much spending "
    f"is directed toward a small group of suppliers.",
    body_style
))

add_chart(story, "chart2_top_vendors.png", 2.0)

# Page 2
story.append(PageBreak())

story.append(Paragraph(
    "Payment Performance and Recommendations", title_style
))

# Question 3
story.append(Paragraph(
    "3. Which payment terms have the highest rate of late payments?",
    heading_style
))

story.append(Paragraph(
    f"Late payments were defined as invoices paid after their stated "
    f"payment terms: Net 15, Net 30, or Net 60. Among payment terms with "
    f"valid payment-day information, <b>{highest_late_term}</b> had the "
    f"highest late-payment rate at {highest_late_rate:.1f}%. "
    f"The comparison helps identify where accounts payable may need "
    f"better scheduling or follow-up.",
    body_style
))

add_chart(story, "chart3_late_payments.png", 2.7)

# Summary table
table_data = [["Payment Terms", "Invoices Analyzed", "Late Invoices", "Late Rate"]]

for term in ["Net 15", "Net 30", "Net 60"]:
    if term in late_summary.index:
        row = late_summary.loc[term]
        table_data.append([
            term,
            f"{int(row['invoices']):,}",
            f"{int(row['late_invoices']):,}",
            f"{row['late_rate']:.1f}%"
        ])

summary_table = Table(
    table_data,
    colWidths=[1.35 * inch, 1.55 * inch, 1.4 * inch, 1.2 * inch]
)

summary_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#183153")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 8),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CCCCCC")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
        colors.white, colors.HexColor("#F0F3F7")
    ]),
    ("ALIGN", (1, 1), (-1, -1), "CENTER"),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
]))

story.append(Spacer(1, 5))
story.append(summary_table)
story.append(Spacer(1, 12))

# Conclusion and recommendation
story.append(Paragraph("Conclusion and Recommendation", heading_style))

story.append(Paragraph(
    f"The analysis shows that {top_category} is the largest expense "
    f"category and {top_vendor} is the vendor receiving the most net "
    f"spending. It also shows that {highest_late_term} payment terms have "
    f"the highest late-payment rate. Management should regularly review "
    f"major expense categories, monitor spending among its largest vendors, "
    f"and improve invoice tracking for payment terms with higher late-payment "
    f"rates. These steps can help the company manage expenses, maintain "
    f"vendor relationships, and make payments more consistently.",
    body_style
))

story.append(Spacer(1, 5))
story.append(Paragraph(
    "Data note: The analysis uses the cleaned CSV file. Late-payment rates "
    "exclude missing or invalid payment-day values. Negative amounts were "
    "retained as possible credits or adjustments.",
    small_style
))

doc.build(story)

print("\nPDF REPORT CREATED SUCCESSFULLY")
print("Location: reports/capstone_report.pdf")
print(f"Records analyzed: {record_count:,}")
print(f"Total net spending: ${total_spending:,.2f}")
print(f"Top expense category: {top_category}")
print(f"Top vendor: {top_vendor}")
print(f"Highest late-payment rate: {highest_late_term} ({highest_late_rate:.1f}%)")
