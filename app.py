import re
import io
import streamlit as st
import pdfplumber

st.set_page_config(page_title="ITR Tax Tracker (New Regime)", layout="centered")

st.title("Personal ITR Tax Tracker — New Regime")
st.caption(
    "For personal tracking only — not a substitute for filing your actual ITR or "
    "advice from a CA. Upload your documents below; figures are auto-extracted "
    "where possible, but PDF formats vary a lot between employers/portals, so "
    "**please verify every pre-filled number before trusting the result.**"
)

FY = st.selectbox("Financial Year", ["FY 2025-26 (AY 2026-27)", "FY 2024-25 (AY 2025-26)"])

# ---------------------------------------------------------------------------
# PDF TEXT EXTRACTION HELPERS
# ---------------------------------------------------------------------------

def extract_text(uploaded_file):
    """Pull all text out of an uploaded PDF using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(uploaded_file.read())) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text += page_text + "\n"
    except Exception as e:
        st.warning(f"Could not read {uploaded_file.name}: {e}")
    return text


def find_amount(text, patterns):
    """Try each regex pattern in order; return the first match found as a float, else None."""
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            raw = match.group(1).replace(",", "")
            try:
                return float(raw)
            except ValueError:
                continue
    return None


GROSS_SALARY_PATTERNS = [
    r"gross\s*salary[^\d]{0,25}([\d,]+\.?\d*)",
    r"total\s*gross\s*(?:earnings|salary)[^\d]{0,25}([\d,]+\.?\d*)",
    r"gross\s*earnings[^\d]{0,25}([\d,]+\.?\d*)",
    r"total\s*earnings[^\d]{0,25}([\d,]+\.?\d*)",
]

TDS_SALARY_PATTERNS = [
    r"total\s*tax\s*deducted[^\d]{0,25}([\d,]+\.?\d*)",
    r"tax\s*deducted\s*at\s*source[^\d]{0,25}([\d,]+\.?\d*)",
    r"total\s*(?:amount\s*of\s*)?tds[^\d]{0,25}([\d,]+\.?\d*)",
]

SB_INTEREST_PATTERNS = [
    r"interest\s*from\s*savings\s*bank[^\d]{0,40}([\d,]+\.?\d*)",
    r"savings\s*bank\s*interest[^\d]{0,40}([\d,]+\.?\d*)",
]

FD_INTEREST_PATTERNS = [
    r"interest\s*from\s*(?:fixed|term)\s*deposit[^\d]{0,40}([\d,]+\.?\d*)",
    r"interest\s*from\s*deposit[^\d]{0,40}([\d,]+\.?\d*)",
]

DIVIDEND_PATTERNS = [
    r"dividend[^\d]{0,40}([\d,]+\.?\d*)",
]

TIS_TOTAL_TDS_PATTERNS = [
    r"tds\s*/?\s*tcs\s*(?:deducted|collected)?[^\d]{0,25}([\d,]+\.?\d*)",
    r"total\s*tds[^\d]{0,25}([\d,]+\.?\d*)",
]

# ---------------------------------------------------------------------------
# SECTION 1: Payslips
# ---------------------------------------------------------------------------
st.header("1. Payslips")
payslip_files = st.file_uploader(
    "Upload one or more monthly payslips (PDF). Their gross earnings will be summed.",
    type=["pdf"], accept_multiple_files=True, key="payslips",
)

payslip_gross_sum = 0.0
payslip_months_found = 0
if payslip_files:
    for f in payslip_files:
        text = extract_text(f)
        amt = find_amount(text, GROSS_SALARY_PATTERNS)
        if amt:
            payslip_gross_sum += amt
            payslip_months_found += 1
    if payslip_months_found:
        st.success(f"Extracted gross earnings from {payslip_months_found} of {len(payslip_files)} payslip(s). Running total: ₹{payslip_gross_sum:,.0f}")
    else:
        st.info("Couldn't auto-detect gross earnings in the uploaded payslip(s) — enter the annual figure manually below.")

# ---------------------------------------------------------------------------
# SECTION 2: Form 16
# ---------------------------------------------------------------------------
st.header("2. Form 16")
form16_file = st.file_uploader("Upload Form 16 (PDF)", type=["pdf"], key="form16")

form16_gross = None
form16_tds = None
if form16_file:
    text = extract_text(form16_file)
    form16_gross = find_amount(text, GROSS_SALARY_PATTERNS)
    form16_tds = find_amount(text, TDS_SALARY_PATTERNS)
    if form16_gross or form16_tds:
        st.success("Extracted from Form 16 — please verify below.")
    else:
        st.info("Couldn't auto-detect figures in Form 16 — enter manually below.")

# ---------------------------------------------------------------------------
# SECTION 3: AIS
# ---------------------------------------------------------------------------
st.header("3. AIS (Annual Information Statement)")
ais_file = st.file_uploader("Upload AIS (PDF)", type=["pdf"], key="ais")

ais_sb_interest = None
ais_fd_interest = None
ais_dividend = None
if ais_file:
    text = extract_text(ais_file)
    ais_sb_interest = find_amount(text, SB_INTEREST_PATTERNS)
    ais_fd_interest = find_amount(text, FD_INTEREST_PATTERNS)
    ais_dividend = find_amount(text, DIVIDEND_PATTERNS)
    if any([ais_sb_interest, ais_fd_interest, ais_dividend]):
        st.success("Extracted from AIS — please verify below.")
    else:
        st.info("Couldn't auto-detect figures in AIS — enter manually below.")

# ---------------------------------------------------------------------------
# SECTION 4: TIS
# ---------------------------------------------------------------------------
st.header("4. TIS (Taxpayer Information Summary)")
tis_file = st.file_uploader("Upload TIS (PDF)", type=["pdf"], key="tis")

tis_total_tds = None
if tis_file:
    text = extract_text(tis_file)
    tis_total_tds = find_amount(text, TIS_TOTAL_TDS_PATTERNS)
    if tis_total_tds:
        st.success("Extracted from TIS — please verify below.")
    else:
        st.info("Couldn't auto-detect a TDS/TCS total in TIS — enter manually below.")

# ---------------------------------------------------------------------------
# SECTION 5: Confirm / edit the extracted figures
# ---------------------------------------------------------------------------
st.header("5. Confirm figures before calculating")
st.caption("Pre-filled where extraction succeeded. Edit anything that looks wrong.")

default_gross = form16_gross or payslip_gross_sum or 0.0
gross_salary = st.number_input("Gross salary (annual)", min_value=0.0, step=1000.0, value=float(default_gross))

nps_employer = st.number_input(
    "Employer NPS contribution — 80CCD(2) (only deduction allowed under New Regime, if applicable)",
    min_value=0.0, step=1000.0, value=0.0,
)

sb_interest = st.number_input("Savings bank interest (from AIS)", min_value=0.0, step=500.0, value=float(ais_sb_interest or 0.0))
fd_interest = st.number_input("FD / deposit interest (from AIS)", min_value=0.0, step=500.0, value=float(ais_fd_interest or 0.0))
dividend_income = st.number_input("Dividend income (from AIS)", min_value=0.0, step=500.0, value=float(ais_dividend or 0.0))

default_tds = form16_tds or 0.0
default_tds_other = tis_total_tds or 0.0
tds_salary = st.number_input("TDS on salary (Form 16)", min_value=0.0, step=500.0, value=float(default_tds))
tds_other = st.number_input("TDS/TCS on other income (AIS / TIS)", min_value=0.0, step=500.0, value=float(default_tds_other))
advance_tax = st.number_input("Advance tax / self-assessment tax paid, if any", min_value=0.0, step=500.0, value=0.0)

# ---------------------------------------------------------------------------
# CALCULATION — New Regime only
# ---------------------------------------------------------------------------

def compute_new_regime_tax(taxable_income, fy):
    if "2025-26" in fy:
        slabs = [
            (400000, 0.00), (400000, 0.05), (400000, 0.10),
            (400000, 0.15), (400000, 0.20), (400000, 0.25),
            (float("inf"), 0.30),
        ]
        rebate_limit = 1200000
    else:
        slabs = [
            (300000, 0.00), (300000, 0.05), (300000, 0.10),
            (300000, 0.15), (300000, 0.20), (float("inf"), 0.30),
        ]
        rebate_limit = 700000

    tax = 0.0
    remaining = taxable_income
    for width, rate in slabs:
        chunk = min(remaining, width)
        if chunk <= 0:
            break
        tax += chunk * rate
        remaining -= chunk

    if taxable_income <= rebate_limit:
        tax = 0.0
    return tax


STANDARD_DEDUCTION = 75000
salary_income = max(0, gross_salary - STANDARD_DEDUCTION - nps_employer)
other_income_total = sb_interest + fd_interest + dividend_income
taxable_income = max(0, salary_income + other_income_total)

base_tax = compute_new_regime_tax(taxable_income, FY)
tax_with_cess = base_tax * 1.04  # 4% Health & Education cess

total_tds_paid = tds_salary + tds_other + advance_tax
net_payable = tax_with_cess - total_tds_paid

# ---------------------------------------------------------------------------
# RESULTS
# ---------------------------------------------------------------------------
st.header("Result")

c1, c2, c3 = st.columns(3)
c1.metric("Taxable income", f"₹{taxable_income:,.0f}")
c2.metric("Tax + cess", f"₹{tax_with_cess:,.0f}")
if net_payable > 0:
    c3.metric("Net payable", f"₹{net_payable:,.0f}")
elif net_payable < 0:
    c3.metric("Net refundable", f"₹{-net_payable:,.0f}")
else:
    c3.metric("Net", "₹0")

st.divider()
st.caption(
    "Notes: extraction is best-effort text pattern matching and can miss or "
    "misread figures depending on your document's layout — always cross-check "
    "before relying on this. Calculation does not account for capital gains, "
    "house property income/loss, surcharge on very high incomes, or marginal "
    "relief nuances. For personal tracking only."
)