import re
import io
import streamlit as st
import pdfplumber

st.set_page_config(
    page_title="ITR Tax Tracker (New Regime)",
    layout="centered",
    page_icon="💰"
)

# Custom CSS for dark theme with interactive elements
st.markdown("""
<style>
    /* Main container styling */
    .stApp {
        background-color: #0E1117;
    }
    .main {
        background: linear-gradient(135deg, #0E1117 0%, #1A1E27 100%);
        padding: 0;
    }
    
    /* Card styling */
    .card {
        background: linear-gradient(145deg, #1A1E27, #14171F);
        border-radius: 16px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        border: 1px solid #2A2E3A;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.4);
    }
    
    /* Header styling */
    .app-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 30px 20px;
        border-radius: 0 0 24px 24px;
        margin: -20px -20px 20px -20px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
    }
    
    /* Section headers */
    .section-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 12px 20px;
        border-radius: 12px;
        margin: 20px 0 15px 0;
        font-weight: 600;
        display: flex;
        align-items: center;
        transition: transform 0.2s ease;
    }
    .section-header:hover {
        transform: scale(1.02);
    }
    
    /* Upload button styling */
    .stFileUploader {
        border: 2px dashed #667eea;
        border-radius: 12px;
        padding: 20px;
        background: #1A1E27;
        transition: border-color 0.3s ease, background 0.3s ease;
    }
    .stFileUploader:hover {
        border-color: #00D9A0;
        background: #1E2330;
    }
    
    /* Metric cards */
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #1A1E27, #14171F);
        border-radius: 16px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        border: 1px solid #2A2E3A;
    }
    
    /* Success messages */
    .stSuccess {
        background: linear-gradient(90deg, #10b981 0%, #059669 100%);
        border-radius: 12px;
        padding: 15px;
        color: white;
    }
    
    /* Info messages */
    .stInfo {
        background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%);
        border-radius: 12px;
        padding: 15px;
        color: white;
    }
    
    /* Number input styling */
    [data-testid="stNumberInput"] {
        border-radius: 12px;
        background: #1A1E27;
    }
    
    /* Select box styling */
    [data-testid="stSelectbox"] {
        border-radius: 12px;
        background: #1A1E27;
    }
    
    /* Progress bar styling */
    .progress-container {
        background: #2A2E3A;
        border-radius: 10px;
        height: 8px;
        margin: 10px 0;
    }
    
    /* Footer styling */
    .footer {
        background: linear-gradient(145deg, #1A1E27, #14171F);
        border-radius: 12px;
        padding: 15px;
        margin-top: 20px;
        text-align: center;
        font-size: 12px;
        color: #9CA3AF;
        border: 1px solid #2A2E3A;
    }
    
    /* Interactive elements */
    .interactive-card {
        cursor: pointer;
    }
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.8rem;
    }
    .status-pending {
        background: linear-gradient(90deg, #f59e0b, #d97706);
        color: white;
    }
    .status-success {
        background: linear-gradient(90deg, #10b981, #059669);
        color: white;
    }
    .status-info {
        background: linear-gradient(90deg, #3b82f6, #2563eb);
        color: white;
    }
    
    /* Animation for new elements */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .fade-in {
        animation: fadeIn 0.3s ease-out;
    }
    
    /* Tool badges */
    .tool-badge {
        display: inline-block;
        background: linear-gradient(90deg, #667eea, #764ba2);
        color: white;
        font-weight: 700;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        margin-right: 10px;
        margin-top: 10px;
    }
    
    /* Category headers */
    .category-header {
        background: linear-gradient(90deg, #00D9A0, #00B4D8);
        color: #0E1117;
        padding: 10px 20px;
        border-radius: 10px;
        margin: 15px 0;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

# App Header with Tool Badges
st.markdown("""
<div class="app-header">
    <h1 style="margin: 0; font-size: 28px;">💰 ITR Tax Tracker</h1>
    <p style="margin: 10px 0 0 0; opacity: 0.9;">New Regime • Smart & Simple</p>
    <div style="margin-top: 15px;">
        <span class="tool-badge">🤖 Auto-Extraction</span>
        <span class="tool-badge">📊 Smart Analysis</span>
        <span class="tool-badge">💡 Easy to Use</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Disclaimer in expandable section
with st.expander("⚠️ Important Disclaimer", expanded=False):
    st.markdown('''
    **For personal tracking only** — not a substitute for filing your actual ITR or advice from a CA.
    
    Upload your documents below; figures are auto-extracted where possible, but PDF formats vary a lot between employers/portals, so **please verify every pre-filled number before trusting the result.**
    
    This tool does not account for capital gains, house property income/loss, surcharge on very high incomes, or marginal relief nuances.
    ''')

st.markdown("""
<div class="card">
    <p style="margin: 0; color: #9CA3AF; font-size: 14px;">
        📱 Select your financial year and upload documents to get started
    </p>
</div>
""", unsafe_allow_html=True)

FY = st.selectbox(
    "📅 Financial Year",
    ["FY 2025-26 (AY 2026-27)", "FY 2024-25 (AY 2025-26)"],
    label_visibility="collapsed"
)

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
st.markdown("""
<div class="section-header">
    <span style="font-size: 24px; margin-right: 10px;">📄</span>
    <span>1. Payslips</span>
</div>
""", unsafe_allow_html=True)

with st.expander("📄 Upload Payslips", expanded=False):
    st.markdown("""
    <p style="margin: 0 0 15px 0; color: #9CA3AF; font-size: 14px;">
        Upload one or more monthly payslips (PDF). Their gross earnings will be summed.
    </p>
    """, unsafe_allow_html=True)
    
    payslip_files = st.file_uploader(
        "📤 Upload payslips",
        type=["pdf"], 
        accept_multiple_files=True, 
        key="payslips",
        label_visibility="collapsed"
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
        st.markdown(f"""
        <div class="card fade-in" style="background: linear-gradient(90deg, #10b981 0%, #059669 100%); color: white;">
            <p style="margin: 0; font-size: 16px;">✅ Extracted from {payslip_months_found} of {len(payslip_files)} payslip(s)</p>
            <p style="margin: 5px 0 0 0; font-size: 20px; font-weight: bold;">₹{payslip_gross_sum:,.0f}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card fade-in" style="background: linear-gradient(90deg, #f59e0b 0%, #d97706 100%); color: white;">
            <p style="margin: 0; font-size: 14px;">⚠️ Couldn't auto-detect gross earnings — enter manually below</p>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SECTION 2: Form 16
# ---------------------------------------------------------------------------
st.markdown("""
<div class="section-header">
    <span style="font-size: 24px; margin-right: 10px;">📋</span>
    <span>2. Form 16</span>
</div>
""", unsafe_allow_html=True)

with st.expander("📋 Upload Form 16", expanded=False):
    form16_file = st.file_uploader(
        "📤 Upload Form 16",
        type=["pdf"], 
        key="form16",
        label_visibility="collapsed"
    )

form16_gross = None
form16_tds = None
if form16_file:
    text = extract_text(form16_file)
    form16_gross = find_amount(text, GROSS_SALARY_PATTERNS)
    form16_tds = find_amount(text, TDS_SALARY_PATTERNS)
    if form16_gross or form16_tds:
        st.markdown("""
        <div class="card fade-in" style="background: linear-gradient(90deg, #10b981 0%, #059669 100%); color: white;">
            <p style="margin: 0; font-size: 16px;">✅ Extracted from Form 16 — please verify below</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card fade-in" style="background: linear-gradient(90deg, #f59e0b 0%, #d97706 100%); color: white;">
            <p style="margin: 0; font-size: 14px;">⚠️ Couldn't auto-detect figures — enter manually below</p>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SECTION 3: AIS
# ---------------------------------------------------------------------------
st.markdown("""
<div class="section-header">
    <span style="font-size: 24px; margin-right: 10px;">📊</span>
    <span>3. AIS (Annual Information Statement)</span>
</div>
""", unsafe_allow_html=True)

with st.expander("📊 Upload AIS", expanded=False):
    ais_file = st.file_uploader(
        "📤 Upload AIS",
        type=["pdf"], 
        key="ais",
        label_visibility="collapsed"
    )

ais_sb_interest = None
ais_fd_interest = None
ais_dividend = None
if ais_file:
    text = extract_text(ais_file)
    ais_sb_interest = find_amount(text, SB_INTEREST_PATTERNS)
    ais_fd_interest = find_amount(text, FD_INTEREST_PATTERNS)
    ais_dividend = find_amount(text, DIVIDEND_PATTERNS)
    if any([ais_sb_interest, ais_fd_interest, ais_dividend]):
        st.markdown("""
        <div class="card fade-in" style="background: linear-gradient(90deg, #10b981 0%, #059669 100%); color: white;">
            <p style="margin: 0; font-size: 16px;">✅ Extracted from AIS — please verify below</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card fade-in" style="background: linear-gradient(90deg, #f59e0b 0%, #d97706 100%); color: white;">
            <p style="margin: 0; font-size: 14px;">⚠️ Couldn't auto-detect figures — enter manually below</p>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SECTION 4: TIS
# ---------------------------------------------------------------------------
st.markdown("""
<div class="section-header">
    <span style="font-size: 24px; margin-right: 10px;">📈</span>
    <span>4. TIS (Taxpayer Information Summary)</span>
</div>
""", unsafe_allow_html=True)

with st.expander("📈 Upload TIS", expanded=False):
    tis_file = st.file_uploader(
        "📤 Upload TIS",
        type=["pdf"], 
        key="tis",
        label_visibility="collapsed"
    )

tis_total_tds = None
if tis_file:
    text = extract_text(tis_file)
    tis_total_tds = find_amount(text, TIS_TOTAL_TDS_PATTERNS)
    if tis_total_tds:
        st.markdown("""
        <div class="card fade-in" style="background: linear-gradient(90deg, #10b981 0%, #059669 100%); color: white;">
            <p style="margin: 0; font-size: 16px;">✅ Extracted from TIS — please verify below</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card fade-in" style="background: linear-gradient(90deg, #f59e0b 0%, #d97706 100%); color: white;">
            <p style="margin: 0; font-size: 14px;">⚠️ Couldn't auto-detect TDS/TCS total — enter manually below</p>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SECTION 5: Confirm / edit the extracted figures
# ---------------------------------------------------------------------------
st.markdown("""
<div class="section-header">
    <span style="font-size: 24px; margin-right: 10px;">✏️</span>
    <span>5. Confirm figures before calculating</span>
</div>
""", unsafe_allow_html=True)

with st.expander("✏️ Edit Figures", expanded=True):
    st.markdown("""
    <p style="margin: 0 0 15px 0; color: #9CA3AF; font-size: 14px;">
        Pre-filled where extraction succeeded. Edit anything that looks wrong.
    </p>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="category-header">
        💼 Income Details
    </div>
    """, unsafe_allow_html=True)

default_gross = form16_gross or payslip_gross_sum or 0.0
gross_salary = st.number_input(
    "💰 Gross salary (annual)", 
    min_value=0.0, 
    step=1000.0, 
    value=float(default_gross)
)

nps_employer = st.number_input(
    "🏦 Employer NPS contribution — 80CCD(2) (only deduction allowed under New Regime)",
    min_value=0.0, 
    step=1000.0, 
    value=0.0,
)

st.markdown("""
    <div class="category-header">
        📊 Other Income (from AIS)
    </div>
    """, unsafe_allow_html=True)

sb_interest = st.number_input(
    "🏧 Savings bank interest", 
    min_value=0.0, 
    step=500.0, 
    value=float(ais_sb_interest or 0.0)
)
fd_interest = st.number_input(
    "📈 FD / deposit interest", 
    min_value=0.0, 
    step=500.0, 
    value=float(ais_fd_interest or 0.0)
)
dividend_income = st.number_input(
    "📈 Dividend income", 
    min_value=0.0, 
    step=500.0, 
    value=float(ais_dividend or 0.0)
)

st.markdown("""
    <div class="category-header">
        💳 Tax Payments
    </div>
    """, unsafe_allow_html=True)

default_tds = form16_tds or 0.0
default_tds_other = tis_total_tds or 0.0
tds_salary = st.number_input(
    "✂️ TDS on salary (Form 16)", 
    min_value=0.0, 
    step=500.0, 
    value=float(default_tds)
)
tds_other = st.number_input(
    "✂️ TDS/TCS on other income (AIS / TIS)", 
    min_value=0.0, 
    step=500.0, 
    value=float(default_tds_other)
)
advance_tax = st.number_input(
    "💵 Advance tax / self-assessment tax paid", 
    min_value=0.0, 
    step=500.0, 
    value=0.0
)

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
st.markdown("""
<div class="section-header">
    <span style="font-size: 24px; margin-right: 10px;">🎯</span>
    <span>Results</span>
</div>
""", unsafe_allow_html=True)

# Result cards with gradient backgrounds
st.markdown(f"""
<div class="card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; text-align: center;">
    <p style="margin: 0; font-size: 14px; opacity: 0.9;">Taxable Income</p>
    <p style="margin: 5px 0 0 0; font-size: 32px; font-weight: bold;">₹{taxable_income:,.0f}</p>
</div>
""", unsafe_allow_html=True)

c1, c2 = st.columns(2)

with c1:
    if net_payable > 0:
        st.markdown(f"""
        <div class="card" style="background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%); color: white; text-align: center;">
            <p style="margin: 0; font-size: 14px; opacity: 0.9;">Net Payable</p>
            <p style="margin: 5px 0 0 0; font-size: 28px; font-weight: bold;">₹{net_payable:,.0f}</p>
        </div>
        """, unsafe_allow_html=True)
    elif net_payable < 0:
        st.markdown(f"""
        <div class="card" style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); color: white; text-align: center;">
            <p style="margin: 0; font-size: 14px; opacity: 0.9;">Net Refundable</p>
            <p style="margin: 5px 0 0 0; font-size: 28px; font-weight: bold;">₹{-net_payable:,.0f}</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card" style="background: linear-gradient(135deg, #6b7280 0%, #4b5563 100%); color: white; text-align: center;">
            <p style="margin: 0; font-size: 14px; opacity: 0.9;">Net</p>
            <p style="margin: 5px 0 0 0; font-size: 28px; font-weight: bold;">₹0</p>
        </div>
        """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="card" style="background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); color: white; text-align: center;">
        <p style="margin: 0; font-size: 14px; opacity: 0.9;">Tax + Cess</p>
        <p style="margin: 5px 0 0 0; font-size: 28px; font-weight: bold;">₹{tax_with_cess:,.0f}</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div class="footer">
    <p style="margin: 0; font-size: 12px; color: #9CA3AF;">
        📝 <strong>Notes:</strong> Extraction is best-effort text pattern matching and can miss or misread figures depending on your document's layout — always cross-check before relying on this. Calculation does not account for capital gains, house property income/loss, surcharge on very high incomes, or marginal relief nuances. For personal tracking only.
    </p>
</div>
""", unsafe_allow_html=True)