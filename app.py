
import os
import hashlib
from io import BytesIO

import streamlit as st
import pymupdf as fitz
from PIL import Image
from dotenv import load_dotenv


# =========================================================
# 1. PAGE CONFIGURATION AND ENVIRONMENT
# =========================================================

st.set_page_config(
    page_title="AI Invoice Verification System",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    try:
        api_key = st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = None

# =========================================================
# 2. PROJECT MODULES
# =========================================================

from src.invoice_reader import extract_invoice_text
from src.ai_extractor import extract_invoice_data
from src.invoice_validator import validate_invoice
from src.duplicate_checker import check_and_save_invoice


# =========================================================
# 3. PROFESSIONAL DASHBOARD CSS
# =========================================================

st.markdown("""
<style>

/* =====================================================
   1. GLOBAL APPLICATION
===================================================== */

:root {
    --primary: #174a6e;
    --primary-dark: #103650;
    --accent: #2b7da8;
    --background: #f4f7fb;
    --surface: #ffffff;
    --text: #243b53;
    --muted: #687d90;
    --border: #dce5ed;
}

[data-testid="stAppViewContainer"] {
    background-color: var(--background);
}

[data-testid="stMain"] {
    color: var(--text);
}

[data-testid="stMainBlockContainer"],
.block-container {
    width: 100% !important;
    max-width: 100% !important;
    padding: 2rem 3rem 3rem 3rem !important;
    box-sizing: border-box !important;
}


/* =====================================================
   2. TYPOGRAPHY
===================================================== */

html, body, [class*="css"] {
    font-family: "Segoe UI", Arial, sans-serif;
}

h1 {
    color: var(--primary-dark) !important;
    font-size: 2.45rem !important;
    font-weight: 750 !important;
    letter-spacing: -0.8px;
}

h2 {
    color: var(--primary) !important;
    font-size: 1.85rem !important;
    font-weight: 700 !important;
}

h3 {
    color: var(--primary) !important;
    font-size: 1.4rem !important;
    font-weight: 650 !important;
}

p, li, label {
    font-size: 1rem !important;
    line-height: 1.65 !important;
    color: var(--text);
}


/* =====================================================
   3. DASHBOARD HEADER
===================================================== */

.dashboard-header {
    background: linear-gradient(
        120deg,
        #103650 0%,
        #174f73 55%,
        #287da5 100%
    );

    padding: 35px 38px;
    border-radius: 16px;
    margin-bottom: 28px;

    color: white;

    box-shadow: 0 5px 18px rgba(16, 54, 80, 0.13);
}

.dashboard-header h1 {
    color: white !important;
    font-size: 2.3rem !important;
    font-weight: 750 !important;
    margin: 0 0 10px 0;
}

.dashboard-header p {
    color: #e1edf5 !important;
    font-size: 1.05rem !important;
    margin: 0;
}


/* =====================================================
   4. SECTION HEADINGS
===================================================== */

.section-heading {
    color: var(--primary);
    font-size: 1.35rem;
    font-weight: 700;
    margin-top: 20px;
    margin-bottom: 15px;
}

[data-testid="stSubheader"] {
    color: var(--primary);
    font-weight: 700;
}


/* =====================================================
   5. DASHBOARD STATUS CARDS
===================================================== */

.status-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 13px;

    padding: 20px;
    min-height: 115px;

    box-shadow: 0 3px 10px rgba(30, 60, 90, 0.045);

    transition: transform 0.2s ease,
                box-shadow 0.2s ease;
}

.status-card:hover {
    transform: translateY(-3px);

    box-shadow: 0 6px 16px rgba(30, 60, 90, 0.09);
}

.status-card-title {
    color: var(--muted);
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.5px;
    margin-bottom: 12px;
}

.status-card-value {
    color: var(--primary);
    font-size: 1.15rem;
    font-weight: 750;
}


/* =====================================================
   6. FILE UPLOAD AREA
===================================================== */

[data-testid="stFileUploader"] {
    background: var(--surface);
    border: 2px dashed #9ab5ca;
    border-radius: 14px;
    padding: 22px;

    transition: border-color 0.2s ease,
                background-color 0.2s ease;
}

[data-testid="stFileUploader"]:hover {
    border-color: var(--accent);
    background-color: #fafdff;
}

[data-testid="stFileUploader"] section {
    background: transparent;
}


/* =====================================================
   7. BUTTONS
===================================================== */

.stButton button {
    background-color: transparent !important;
    color: #173b57 !important;
    border: 1px solid #dce5ed !important;
    box-shadow: none !important;
}

.stButton button:hover {
    background-color: #eef3f7 !important;
    color: #173b57 !important;
    border-color: #b8c9d8 !important;
}

.stButton button:hover {
    border-color: var(--accent);
    color: var(--primary);
}

.stButton button[kind="primary"] {
    background: var(--primary);
    border-color: var(--primary);
    color: white;
}

.stButton button[kind="primary"]:hover {
    background: #21658c;
    border-color: #21658c;
    color: white;
}


/* =====================================================
   8. INPUT FIELDS
===================================================== */

[data-testid="stTextInput"] input {
    min-height: 48px;

    font-size: 1rem !important;

    border-radius: 8px;
    border-color: var(--border);
}

[data-testid="stTextInput"] input:disabled {
    background-color: #f7f9fc;
    color: #43566a;
    opacity: 1;
}

[data-testid="stTextArea"] textarea {
    font-size: 0.98rem !important;
    line-height: 1.6;
    border-radius: 9px;
}


/* =====================================================
   9. METRIC CARDS
===================================================== */

[data-testid="stMetric"] {
    background: var(--surface);

    padding: 20px;

    border: 1px solid var(--border);
    border-radius: 12px;

    box-shadow: 0 2px 8px rgba(30, 60, 90, 0.04);
}

[data-testid="stMetricLabel"] {
    color: var(--muted);
    font-size: 0.95rem !important;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: var(--primary);
    font-size: 1.8rem !important;
    font-weight: 750;
}


/* =====================================================
   10. EXPANDERS
===================================================== */

[data-testid="stExpander"] {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 11px;
    overflow: hidden;
}

[data-testid="stExpander"] summary {
    font-weight: 650;
    color: var(--primary);
}


/* =====================================================
   11. ALERTS AND STATUS MESSAGES
===================================================== */

[data-testid="stAlert"] {
    border-radius: 10px;
    padding: 14px 18px;
}

[data-testid="stAlert"] p {
    font-size: 1rem !important;
}


/* =====================================================
   12. DATA TABLE
===================================================== */

[data-testid="stDataFrame"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
}


/* =====================================================
   13. SIDEBAR
===================================================== */

[data-testid="stSidebar"] {
    background-color: #eaf1f7;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] h2 {
    font-size: 1.4rem !important;
    color: var(--primary-dark) !important;
}

[data-testid="stSidebar"] p {
    font-size: 0.95rem !important;
}


/* =====================================================
   14. DIVIDERS
===================================================== */

hr {
    border-color: var(--border) !important;

    margin-top: 1.6rem !important;
    margin-bottom: 1.6rem !important;

    opacity: 0.9;
}


/* =====================================================
   15. RESPONSIVE DESIGN
===================================================== */

@media (max-width: 1024px) {

    [data-testid="stMainBlockContainer"],
    .block-container {
        padding: 1.5rem !important;
    }

    h1 {
        font-size: 2rem !important;
    }

    .dashboard-header {
        padding: 25px;
    }
}

@media (max-width: 768px) {

    [data-testid="stMainBlockContainer"],
    .block-container {
        padding: 1rem !important;
    }

    h1 {
        font-size: 1.7rem !important;
    }

    h2 {
        font-size: 1.45rem !important;
    }

    h3 {
        font-size: 1.2rem !important;
    }

    .dashboard-header {
        padding: 22px;
        border-radius: 11px;
    }

    .dashboard-header h1 {
        font-size: 1.7rem !important;
    }

    .status-card {
        min-height: 95px;
        padding: 14px;
    }
}


/* =====================================================
   16. REMOVE UNNECESSARY TOP WHITESPACE
===================================================== */

[data-testid="stMainBlockContainer"] {
    padding-top: 1.8rem !important;
}


/* =====================================================
   17. SMOOTH PAGE PRESENTATION
===================================================== */

[data-testid="stAppViewContainer"] {
    scroll-behavior: smooth;
}


/* =====================================================
   FINAL READABILITY IMPROVEMENTS
===================================================== */

/* Main page text */
[data-testid="stMain"] {
    font-size: 18px !important;
}

[data-testid="stMain"] p,
[data-testid="stMain"] li {
    font-size: 17px !important;
    line-height: 1.7 !important;
}

/* Main headings */
h1 {
    font-size: 2.8rem !important;
    line-height: 1.25 !important;
}

h2 {
    font-size: 2.1rem !important;
}

h3 {
    font-size: 1.65rem !important;
}

/* Dashboard header */
.dashboard-header {
    padding: 42px !important;
}

.dashboard-header h1 {
    font-size: 2.7rem !important;
}

.dashboard-header p {
    font-size: 1.2rem !important;
}

/* Section headings */
.section-heading {
    font-size: 1.65rem !important;
}

/* Status cards */
.status-card-title {
    font-size: 1.05rem !important;
}

.status-card-value {
    font-size: 1.35rem !important;
}

/* Sidebar */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] li {
    font-size: 1.05rem !important;
    line-height: 1.8 !important;
}

[data-testid="stSidebar"] h2 {
    font-size: 1.65rem !important;
}

/* Upload section */
[data-testid="stFileUploader"] {
    padding: 28px !important;
}

[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] p {
    font-size: 1.05rem !important;
}

/* Buttons */
.stButton button {
    font-size: 1.1rem !important;
    min-height: 54px !important;
}

/* Input fields */
[data-testid="stTextInput"] input {
    font-size: 1.1rem !important;
    min-height: 52px !important;
}

[data-testid="stTextArea"] textarea {
    font-size: 1.05rem !important;
}

/* Metrics */
[data-testid="stMetricLabel"] {
    font-size: 1.05rem !important;
}

[data-testid="stMetricValue"] {
    font-size: 2.1rem !important;
}

/* Alerts */
[data-testid="stAlert"] p {
    font-size: 1.05rem !important;
}

/* Responsive adjustments */
@media (max-width: 768px) {
    h1 {
        font-size: 2rem !important;
    }

    h2 {
        font-size: 1.6rem !important;
    }

    .dashboard-header h1 {
        font-size: 2rem !important;
    }

    [data-testid="stMain"] p,
    [data-testid="stMain"] li {
        font-size: 1rem !important;
    }
}


/* =====================================================
   GLOBAL FONT SIZE FIX - STREAMLIT
   Keep this section at the VERY END of the CSS.
===================================================== */

/* Increase the base application font */
html {
    font-size: 20px !important;
}

[data-testid="stAppViewContainer"] {
    font-size: 18px !important;
}

/* Main content text */
[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li {
    font-size: 18px !important;
    line-height: 1.7 !important;
}

/* Headings */
[data-testid="stMain"] h1 {
    font-size: 40px !important;
    line-height: 1.3 !important;
}

[data-testid="stMain"] h2 {
    font-size: 30px !important;
}

[data-testid="stMain"] h3 {
    font-size: 24px !important;
}

/* Header */
.dashboard-header {
    padding: 42px !important;
}

.dashboard-header h1 {
    font-size: 38px !important;
}

.dashboard-header p {
    font-size: 19px !important;
}

/* Status cards */
.status-card-title {
    font-size: 16px !important;
}

.status-card-value {
    font-size: 21px !important;
}

/* Sidebar */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] li,
[data-testid="stSidebar"] label {
    font-size: 17px !important;
    line-height: 1.7 !important;
}

[data-testid="stSidebar"] h2 {
    font-size: 25px !important;
}

/* Upload section */
[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] button {
    font-size: 17px !important;
}

/* Buttons */
[data-testid="stButton"] button {
    font-size: 18px !important;
    min-height: 52px !important;
}

/* Input controls */
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    font-size: 17px !important;
}

/* Alerts */
[data-testid="stAlert"] p {
    font-size: 17px !important;
}

/* Metrics */
[data-testid="stMetricLabel"] {
    font-size: 17px !important;
}

[data-testid="stMetricValue"] {
    font-size: 32px !important;
}

/* Footer and secondary text */
[data-testid="stCaptionContainer"] p {
    font-size: 15px !important;
}

/* Mobile */
@media (max-width: 768px) {
    [data-testid="stMain"] h1 {
        font-size: 30px !important;
    }

    [data-testid="stMain"] h2 {
        font-size: 24px !important;
    }

    [data-testid="stMain"] p {
        font-size: 16px !important;
    }
}


/* =====================================================
   BODY CONTENT READABILITY FIX
===================================================== */

/* General body content */
[data-testid="stMain"] p,
[data-testid="stMain"] li,
[data-testid="stMain"] label,
[data-testid="stMarkdownContainer"] p {
    font-size: 19px !important;
    line-height: 1.8 !important;
    color: #263e52 !important;
}

/* System overview cards */
.status-card-title {
    font-size: 17px !important;
    font-weight: 600 !important;
}

.status-card-value {
    font-size: 22px !important;
    font-weight: 700 !important;
}

/* Sidebar content */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] li,
[data-testid="stSidebar"] label {
    font-size: 18px !important;
    line-height: 1.8 !important;
    color: #344e63 !important;
}

/* Upload section descriptions */
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] label,
[data-testid="stFileUploader"] small {
    font-size: 17px !important;
    line-height: 1.6 !important;
}

/* Workflow descriptions */
.workflow-description {
    font-size: 18px !important;
    line-height: 1.7 !important;
    color: #52677a !important;
}

/* Footer */
.footer-text {
    font-size: 15px !important;
    color: #687d90 !important;
}

/* Captions and secondary content */
[data-testid="stCaptionContainer"] p {
    font-size: 16px !important;
    line-height: 1.6 !important;
}

/* Ensure card content is readable */
.status-card {
    padding: 24px !important;
    min-height: 125px !important;
}

/* Upload information */
[data-testid="stFileUploader"] {
    padding: 30px !important;
}


/* =====================================================
   SIDEBAR - PROCESSING MODULES READABILITY
===================================================== */

/* Sidebar section headings */
[data-testid="stSidebar"] h2 {
    font-size: 26px !important;
    font-weight: 750 !important;
    line-height: 1.4 !important;
    margin-bottom: 18px !important;
}

/* All sidebar text */
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] li,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    font-size: 18px !important;
    line-height: 1.9 !important;
}

/* Processing module names */
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    font-size: 18px !important;
    line-height: 1.9 !important;
    color: #344e63 !important;
    font-weight: 500 !important;
}

/* Sidebar spacing */
[data-testid="stSidebar"] hr {
    margin-top: 22px !important;
    margin-bottom: 22px !important;
}

/* =====================================================
   WORKFLOW DESCRIPTIONS
===================================================== */

.workflow-description {
    font-size: 18px !important;
    line-height: 1.8 !important;
    color: #425b70 !important;
}

/* =====================================================
   FOOTER READABILITY
===================================================== */

.footer-text {
    font-size: 16px !important;
    line-height: 1.7 !important;
    color: #52677a !important;
}

/* =====================================================
   UPLOAD INFORMATION MESSAGE
===================================================== */

[data-testid="stAlert"] p {
    font-size: 18px !important;
    line-height: 1.7 !important;
}


/* =====================================================
   INVOICE DETAILS - LARGE FONT AND READABILITY
===================================================== */

/* All field labels */
[data-testid="stTextInput"] label,
[data-testid="stNumberInput"] label,
[data-testid="stDateInput"] label,
[data-testid="stSelectbox"] label,
[data-testid="stTextArea"] label {
    font-size: 18px !important;
    font-weight: 600 !important;
    color: #263f55 !important;
    margin-bottom: 8px !important;
}

/* Input field values */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stSelectbox"] div[data-baseweb="select"] {
    font-size: 18px !important;
    min-height: 52px !important;
    color: #263f55 !important;
}

/* Disabled input fields: make text darker */
[data-testid="stTextInput"] input:disabled,
[data-testid="stNumberInput"] input:disabled {
    color: #344e63 !important;
    -webkit-text-fill-color: #344e63 !important;
    opacity: 1 !important;
    font-weight: 500 !important;
}

/* Section headings */
[data-testid="stMain"] h2 {
    font-size: 28px !important;
    font-weight: 750 !important;
    color: #174a6e !important;
}

[data-testid="stMain"] h3 {
    font-size: 23px !important;
}

/* Small section descriptions */
[data-testid="stCaptionContainer"] p {
    font-size: 17px !important;
    color: #52677a !important;
    line-height: 1.7 !important;
}

/* Financial summary cards */
[data-testid="stMetric"] {
    padding: 24px !important;
    min-height: 100px !important;
}

[data-testid="stMetricLabel"] {
    font-size: 18px !important;
    font-weight: 600 !important;
    color: #52677a !important;
}

[data-testid="stMetricValue"] {
    font-size: 28px !important;
    font-weight: 750 !important;
    color: #174a6e !important;
}

/* Line-item table */
[data-testid="stDataFrame"] {
    font-size: 17px !important;
}

[data-testid="stDataFrame"] th,
[data-testid="stDataFrame"] td {
    font-size: 17px !important;
}

/* JSON and extracted information */
[data-testid="stJson"] {
    font-size: 17px !important;
}

/* Verification messages */
[data-testid="stAlert"] p {
    font-size: 17px !important;
    line-height: 1.7 !important;
}

/* Improve spacing between invoice sections */
[data-testid="stMain"] hr {
    margin-top: 25px !important;
    margin-bottom: 25px !important;
}

/* Responsive sizing */
@media (max-width: 768px) {
    [data-testid="stTextInput"] label,
    [data-testid="stTextInput"] input {
        font-size: 16px !important;
    }

    [data-testid="stMain"] h2 {
        font-size: 23px !important;
    }
}

</style>
""", unsafe_allow_html=True)



# =========================================================
# 4. SESSION STATE
# =========================================================

defaults = {
    "invoice_data": None,
    "invoice_filename": None,
    "invoice_file_hash": None,
    "duplicate_result": None,
    "extracted_text": None
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def display_value(value):

    if value is None:
        return "Not found"

    if str(value).strip() == "":
        return "Not found"

    return str(value)


def format_tax_rate(value):

    if value is None or str(value).strip() == "":
        return "Not found"

    try:

        raw_value = str(value).strip()

        has_percent_symbol = "%" in raw_value

        number = float(
            raw_value.replace("%", "").strip()
        )

        if not has_percent_symbol and 0 < number < 1:
            number *= 100

        return f"{number:.2f}%"

    except (ValueError, TypeError):

        return str(value)


# =========================================================
# 6. SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("## InvoiceFlow AI")

    st.caption("Invoice processing dashboard")

    st.divider()

    st.subheader("System Status")

    if api_key:

        st.success("Gemini AI connected")

    else:

        st.error("Gemini API key missing")

    st.success("OCR module configured")

    st.success("Python validator available")

    st.success("SQLite database module available")

    st.divider()

    st.markdown("### Processing Modules")

    st.caption(" Gemini AI Extraction")
    st.caption(" PDF and Image Reader")
    st.caption(" Multi-pass OCR")
    st.caption(" Duplicate Detection")
    st.caption(" Financial Verification")

    st.divider()

    st.caption("Version 1.0 | Development")


# =========================================================
# 7. MAIN DASHBOARD HEADER
# =========================================================


st.markdown(
    """
<div class="dashboard-header">
    <h1> AI Invoice Verification System</h1>
    <p>
        Intelligent invoice extraction, duplicate detection
        and financial verification platform.
    </p>
</div>
""",
    unsafe_allow_html=True
)



# =========================================================
# 8. SYSTEM OVERVIEW CARDS
# =========================================================

st.markdown("### System Overview")

card1, card2, card3, card4 = st.columns(4)

with card1:

    st.markdown("""
    <div class="status-card">
        <div class="status-card-title">AI ENGINE</div>
        <div class="status-card-value">🤖 Gemini AI</div>
    </div>
    """, unsafe_allow_html=True)

with card2:

    st.markdown("""
    <div class="status-card">
        <div class="status-card-title">DOCUMENT READER</div>
        <div class="status-card-value">📄 Tesseract OCR</div>
    </div>
    """, unsafe_allow_html=True)

with card3:

    st.markdown("""
    <div class="status-card">
        <div class="status-card-title">DUPLICATE CHECK</div>
        <div class="status-card-value">🔁 SQLite</div>
    </div>
    """, unsafe_allow_html=True)

with card4:

    st.markdown("""
    <div class="status-card">
        <div class="status-card-title">VALIDATION ENGINE</div>
        <div class="status-card-value">🛡️ Python</div>
    </div>
    """, unsafe_allow_html=True)


st.divider()


# =========================================================
# 9. INVOICE UPLOAD
# =========================================================

st.markdown("### 01 · Upload Supplier Invoice")


st.markdown(
    """
    <p style="
        font-size: 19px;
        line-height: 1.8;
        color: #344e63;
        margin-bottom: 15px;
    ">
        Upload a supplier invoice to begin the
        AI extraction and verification process.
    </p>
    """,
    unsafe_allow_html=True
)


uploaded_file = st.file_uploader(
    "Choose an invoice",
    type=["pdf", "png", "jpg", "jpeg"],
    help="Supported formats: PDF, PNG and JPG"
)


# =========================================================
# 10. PROCESS UPLOADED INVOICE
# =========================================================

if uploaded_file is not None:

    file_bytes = uploaded_file.getvalue()

    file_type = uploaded_file.type

    current_file_hash = hashlib.sha256(
        file_bytes
    ).hexdigest()


    # ---------------------------------------------
    # RESET DATA WHEN A DIFFERENT FILE IS UPLOADED
    # ---------------------------------------------

    if st.session_state["invoice_file_hash"] != current_file_hash:

        st.session_state["invoice_data"] = None

        st.session_state["duplicate_result"] = None

        st.session_state["extracted_text"] = None

        st.session_state["invoice_filename"] = uploaded_file.name

        st.session_state["invoice_file_hash"] = current_file_hash


    st.success(
        f"Uploaded successfully: {uploaded_file.name}"
    )


    # =================================================
    # 11. DOCUMENT PREVIEW AND EXTRACTION CONTROLS
    # =================================================

    st.markdown("### 02 · Document Processing")

    preview_col, extraction_col = st.columns(
        [1.1, 1],
        gap="large"
    )


    # ---------------------------------------------
    # LEFT: ORIGINAL INVOICE PREVIEW
    # ---------------------------------------------

    with preview_col:

        st.markdown("#### 📄 Original Invoice")

        try:

            if file_type == "application/pdf":

                with fitz.open(
                    stream=file_bytes,
                    filetype="pdf"
                ) as pdf_document:

                    page_count = len(pdf_document)

                    st.caption(
                        f"Total pages: {page_count}"
                    )

                    if page_count > 0:

                        first_page = pdf_document[0]

                        pix = first_page.get_pixmap(
                            matrix=fitz.Matrix(1.5, 1.5),
                            alpha=False
                        )

                        invoice_image = Image.frombytes(
                            "RGB",
                            [pix.width, pix.height],
                            pix.samples
                        )

                        st.image(
                            invoice_image,
                            caption="Invoice - Page 1",
                            use_container_width=True
                        )

                    else:

                        st.warning(
                            "The PDF contains no pages."
                        )

            else:

                invoice_image = Image.open(
                    BytesIO(file_bytes)
                )

                st.image(
                    invoice_image,
                    caption="Uploaded Invoice",
                    use_container_width=True
                )

        except Exception as error:

            st.error(
                f"Unable to preview invoice: {error}"
            )


    # ---------------------------------------------
    # RIGHT: EXTRACTION CONTROLS
    # ---------------------------------------------

    with extraction_col:

        st.markdown("#### 📑 Invoice Text Extraction")

        st.write(
            "Extract readable text from your invoice "
            "using PDF text extraction or OCR."
        )


        # RAW TEXT EXTRACTION

        if st.button(
            "📄 Extract Invoice Text (PDF / OCR)",
            use_container_width=True,
            key="extract_raw_text"
        ):

            try:

                with st.spinner(
                    "Extracting invoice text..."
                ):

                    extracted_text = extract_invoice_text(
                        file_bytes,
                        file_type
                    )

                if extracted_text:

                    st.session_state["extracted_text"] = extracted_text

                    st.success(
                        "Invoice text extracted successfully!"
                    )

                else:

                    st.session_state["extracted_text"] = None

                    st.warning(
                        "No readable text found. "
                        "Please upload a clearer invoice."
                    )

            except Exception as error:

                st.error(
                    f"Text extraction failed: {error}"
                )


        # GEMINI EXTRACTION

        st.divider()

        st.markdown("#### 🤖 AI Invoice Extraction")

        st.write(
            "Use Gemini AI to convert invoice text "
            "into structured invoice information."
        )

        if st.button(
            "✨ Extract Invoice with Gemini",
            use_container_width=True,
            type="primary",
            key="extract_with_gemini"
        ):

            if not api_key:

                st.error(
                    "Gemini API key is missing. "
                    "Check your .env file."
                )

            else:

                try:

                    with st.spinner(
                        "Reading invoice and analysing its contents..."
                    ):

                        # STEP 1: EXTRACT TEXT

                        invoice_text = extract_invoice_text(
                            file_bytes,
                            file_type
                        )

                        if not invoice_text:

                            st.session_state["invoice_data"] = None

                            st.session_state["duplicate_result"] = None

                            st.warning(
                                "No readable text found. "
                                "Please upload a clearer invoice."
                            )

                        else:

                            st.session_state["extracted_text"] = invoice_text


                            # STEP 2: GEMINI EXTRACTION

                            invoice_data = extract_invoice_data(
                                invoice_text,
                                api_key
                            )

                            if not isinstance(invoice_data, dict):

                                raise ValueError(
                                    "Gemini returned an invalid "
                                    "invoice data structure."
                                )


                            # STEP 3: STORE DATA

                            st.session_state["invoice_data"] = invoice_data


                            # STEP 4: DUPLICATE CHECK

                            duplicate_result = check_and_save_invoice(
                                invoice_data,
                                file_bytes
                            )

                            st.session_state["duplicate_result"] = (
                                duplicate_result
                            )


                            st.success(
                                "Invoice extraction completed successfully!"
                            )

                except Exception as error:

                    st.session_state["invoice_data"] = None

                    st.session_state["duplicate_result"] = None

                    st.error(
                        f"Invoice processing failed: {error}"
                    )


        # DISPLAY RAW EXTRACTED TEXT

        if st.session_state["extracted_text"]:

            with st.expander(
                "View Extracted Invoice Text",
                expanded=False
            ):

                st.text_area(
                    "Extracted Invoice Content",
                    value=st.session_state["extracted_text"],
                    height=350,
                    disabled=True
                )


    # =================================================
    # 12. EXTRACTED INFORMATION - FULL PAGE WIDTH
    # =================================================

    invoice_data = st.session_state.get("invoice_data")

    duplicate_result = st.session_state.get("duplicate_result")


    if invoice_data:

        st.divider()

        st.markdown("### 03 · Extracted Invoice Information")

        st.caption(
            "Structured information identified by Gemini AI."
        )


        # ---------------------------------------------
        # VENDOR INFORMATION
        # ---------------------------------------------

        st.markdown("#### 🏢 Vendor Information")

        vendor_col1, vendor_col2 = st.columns(2)

        with vendor_col1:

            st.text_input(
                "Vendor Name",
                value=display_value(
                    invoice_data.get("vendor_name")
                ),
                disabled=True
            )

            st.text_input(
                "Invoice Number",
                value=display_value(
                    invoice_data.get("invoice_number")
                ),
                disabled=True
            )

        with vendor_col2:

            st.text_input(
                "Vendor Address",
                value=display_value(
                    invoice_data.get("vendor_address")
                ),
                disabled=True
            )

            st.text_input(
                "Purchase Order Number",
                value=display_value(
                    invoice_data.get("purchase_order_number")
                ),
                disabled=True
            )


        # ---------------------------------------------
        # INVOICE DETAILS
        # ---------------------------------------------

        st.divider()

        st.markdown("#### 📅 Invoice Details")

        detail_col1, detail_col2, detail_col3 = st.columns(3)

        with detail_col1:

            st.text_input(
                "Invoice Date",
                value=display_value(
                    invoice_data.get("invoice_date")
                ),
                disabled=True
            )

        with detail_col2:

            st.text_input(
                "Due Date",
                value=display_value(
                    invoice_data.get("due_date")
                ),
                disabled=True
            )

        with detail_col3:

            st.text_input(
                "Currency",
                value=display_value(
                    invoice_data.get("currency")
                ),
                disabled=True
            )


        # ---------------------------------------------
        # FINANCIAL SUMMARY
        # ---------------------------------------------

        st.divider()

        st.markdown("#### 💰 Financial Summary")

        tax_rate_display = format_tax_rate(
            invoice_data.get("tax_rate")
        )

        financial_col1, financial_col2, financial_col3 = st.columns(3)

        with financial_col1:

            st.metric(
                "Subtotal",
                display_value(invoice_data.get("subtotal"))
            )

        with financial_col2:

            st.metric(
                "Credit / Discount",
                display_value(invoice_data.get("credit_or_discount"))
            )

        with financial_col3:

            st.metric(
                "Tax Rate",
                tax_rate_display
            )


        financial_col4, financial_col5 = st.columns(2)

        with financial_col4:

            st.metric(
                "Tax Amount",
                display_value(invoice_data.get("tax_amount"))
            )

        with financial_col5:

            st.metric(
                "Total Due",
                display_value(invoice_data.get("total_due"))
            )


        # ---------------------------------------------
        # LINE ITEMS
        # ---------------------------------------------

        st.divider()

        st.markdown("#### 📦 Invoice Line Items")

        line_items = invoice_data.get("line_items", [])

        if isinstance(line_items, list) and line_items:

            st.dataframe(
                line_items,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No line items were extracted."
            )


        # ---------------------------------------------
        # AI EXTRACTION NOTES
        # ---------------------------------------------

        st.divider()

        st.markdown("#### 📝 AI Extraction Notes")

        notes = invoice_data.get("extraction_notes", [])

        if isinstance(notes, list) and notes:

            for note in notes:

                st.warning(note)

        elif notes:

            st.info(str(notes))

        else:

            st.success(
                "No extraction concerns reported by Gemini."
            )


        # =================================================
        # 13. DUPLICATE INVOICE DETECTION
        # =================================================

        st.divider()

        st.markdown("### 04 · Duplicate Invoice Detection")

        if duplicate_result:

            if duplicate_result.get("is_duplicate"):

                st.error(
                    "🚨 DUPLICATE INVOICE DETECTED"
                )

            else:

                st.success(
                    "✓ NO DUPLICATE FOUND"
                )

            st.info(
                duplicate_result.get(
                    "message",
                    "Duplicate check completed."
                )
            )

        else:

            st.warning(
                "Duplicate detection has not been performed."
            )


        # =================================================
        # 14. FINANCIAL VERIFICATION
        # =================================================

        st.divider()

        st.markdown("### 05 · Financial Verification")

        try:

            verification = validate_invoice(invoice_data)

            is_duplicate = (
                duplicate_result is not None
                and duplicate_result.get("is_duplicate", False)
            )


            # -----------------------------------------
            # FINAL DECISION
            # -----------------------------------------

            if is_duplicate:

                st.error(
                    "🚨 DUPLICATE INVOICE - HUMAN REVIEW REQUIRED"
                )

            elif verification.get("status") == "SAFE TO APPROVE":

                st.success(
                    "✓ SAFE TO APPROVE"
                )

            else:

                st.warning(
                    "⚠ HUMAN REVIEW REQUIRED"
                )


            # -----------------------------------------
            # CALCULATED TOTAL
            # -----------------------------------------

            expected_total = verification.get("expected_total")

            if expected_total is not None:

                currency = invoice_data.get("currency") or ""

                st.metric(
                    "Python Calculated Total",
                    f"{currency} {expected_total}".strip()
                )


            # -----------------------------------------
            # VERIFICATION CHECKS
            # -----------------------------------------

            st.markdown("#### Verification Checks")

            checks = verification.get("checks", [])

            if checks:

                for check in checks:

                    check_name = check.get(
                        "check",
                        "Verification check"
                    )

                    check_details = check.get(
                        "details",
                        ""
                    )

                    if check.get("status") == "PASS":

                        st.success(
                            f"✓ {check_name}: {check_details}"
                        )

                    else:

                        st.warning(
                            f"⚠ {check_name}: {check_details}"
                        )

            else:

                st.info(
                    "No verification checks were returned."
                )

        except Exception as error:

            st.error(
                f"Invoice verification failed: {error}"
            )


    # =================================================
    # 15. PENDING STATE
    # =================================================

    else:

        st.divider()

        st.markdown("### 03 · Extracted Invoice Information")

        st.info(
            "Your invoice is uploaded. Click "
            "'Extract Invoice with Gemini' to populate "
            "the structured invoice information."
        )

        st.warning(
            "Verification is pending until extraction is completed."
        )


# =========================================================
# 16. NO INVOICE UPLOADED
# =========================================================

else:

    st.divider()

    st.info(
        "Upload a supplier invoice to view its preview, "
        "extract information and perform verification."
    )

    st.markdown("### How the system works")

    step1, step2, step3, step4 = st.columns(4)

    with step1:

        st.markdown("#### 1. Upload")

        st.caption(
            "Upload PDF, PNG or JPG invoices."
        )

    with step2:

        st.markdown("#### 2. Extract")

        st.caption(
            "Read invoice text using PDF extraction and OCR."
        )

    with step3:

        st.markdown("#### 3. Analyse")

        st.caption(
            "Gemini extracts structured invoice information."
        )

    with step4:

        st.markdown("#### 4. Verify")

        st.caption(
            "Python checks financial data and duplicates."
        )


# =========================================================
# 17. FOOTER
# =========================================================

st.divider()

st.caption(
    "AI Invoice Verification System | "
    "Powered by Python, Streamlit, Gemini AI, "
    "Tesseract OCR and SQLite"
)
