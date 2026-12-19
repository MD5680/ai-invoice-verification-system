# &#x20;AI Invoice Verification System

An AI-powered invoice processing and verification application built with Python, Streamlit, Gemini AI, Tesseract OCR and SQLite.

The system extracts information from digital and scanned invoices, identifies potential duplicate submissions, validates financial details and flags incomplete or suspicious invoices for human review.

## &#x20;Project Overview

Manual invoice processing can be time-consuming and error-prone. Important information such as vendor names, invoice numbers, line items, tax amounts and totals may be difficult to identify, especially in scanned documents.

This project combines OCR, Generative AI and rule-based validation to simplify invoice processing and support safer invoice review.

### Key Features

- **Invoice Upload:** Supports PDF, PNG and JPG/JPEG files.
- **Digital PDF Extraction:** Extracts embedded text using PyMuPDF.
- **Scanned Invoice OCR:** Uses Tesseract OCR to read image-based invoices.
- **AI-Powered Extraction:** Uses Google Gemini to convert invoice text into structured JSON.
- **Data Normalization:** Cleans missing values, generic placeholders and incomplete line items.
- **Duplicate Detection:** Uses SHA-256 file hashing and normalized vendor/invoice-number matching.
- **Financial Validation:** Uses Python Decimal for financial calculations and consistency checks.
- **Human Review:** Flags incomplete, duplicate or inconsistent invoices for manual verification.
- **Interactive Dashboard:** Displays invoice previews, extracted information, duplicate results and verification outcomes.

## &#x20;Technology Stack

| Technology        | Purpose                                        |
| ----------------- | ---------------------------------------------- |
| Python            | Application logic and validation               |
| Streamlit         | Web application interface                      |
| Google Gemini API | AI-powered invoice extraction                  |
| PyMuPDF           | Digital PDF text extraction and rendering      |
| Tesseract OCR     | Scanned document text recognition              |
| Pytesseract       | Python interface for Tesseract                 |
| Pillow            | Image processing and preprocessing             |
| SQLite            | Invoice record storage and duplicate detection |
| Python Decimal    | Accurate financial calculations                |
| python-dotenv     | Environment variable management                |

## &#x20;System Architecture

```text
                 INVOICE UPLOAD
                       |
                       v
             PDF / PNG / JPG FILE
                       |
                       v
              DOCUMENT READER
                 /         \
                /           \
         Digital PDF      Scanned PDF
              |                |
          PyMuPDF          Tesseract OCR
                \           /
                 \         /
                       |
                       v
              EXTRACTED TEXT
                       |
                       v
                 GEMINI AI
                       |
                       v
             STRUCTURED JSON DATA
                       |
             +---------+---------+
             |                   |
             v                   v
      DUPLICATE CHECK       FINANCIAL CHECK
          SQLite              Python
             |                   |
             +---------+---------+
                       |
                       v
               VERIFICATION RESULT
                       |
             +---------+---------+
             |                   |
             v                   v
        SAFE TO APPROVE    HUMAN REVIEW
```

## &#x20;Project Structure

```text
ai-invoice-verification-system/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
│
├── src/
│   ├── __init__.py
│   ├── ai_extractor.py
│   ├── duplicate_checker.py
│   ├── invoice_reader.py
│   └── invoice_validator.py
│
├── docs/
│   ├── verification_log.md
│   └── questions_and_assumptions.md
│
└── tests/
```

The SQLite database is generated locally when the application initializes its database.

## &#x20;Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/MD5680/ai-invoice-verification-system.git
```

Replace `YOUR_USERNAME` with your GitHub username.

### 2. Navigate to the project folder

```bash
cd ai-invoice-verification-system
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Install Tesseract OCR

Install Tesseract OCR on your operating system.

On Windows, configure its executable path in the environment file.

### 6. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

Replace the API key placeholder with your own Gemini API key.

**Security:** Never upload your `.env` file or API key to GitHub.

### 7. Run the application

```bash
python -m streamlit run app.py
```

The Streamlit application will open in your browser.

## &#x20;Application Workflow

### Step 1: Upload Invoice

Upload a supplier invoice in PDF, PNG or JPG format.

### Step 2: Extract Invoice Text

The system:

- Uses PyMuPDF for digital PDFs.
- Uses Tesseract OCR for scanned PDF pages without embedded text.
- Uses OCR for uploaded invoice images.

### Step 3: AI Invoice Extraction

Gemini AI extracts:

- Vendor name and address
- Invoice number
- Purchase order number
- Invoice date and due date
- Currency
- Line items
- Subtotal
- Credits or discounts
- Tax rate and tax amount
- Total due
- Extraction notes

Missing or unclear values are represented as null rather than invented.

### Step 4: Duplicate Detection

SQLite checks:

- Exact file duplicates using SHA-256.
- Potential duplicates using normalized vendor name and invoice number.

### Step 5: Financial Verification

Python validation checks required information and financial consistency.

### Step 6: Verification Result

The application displays one of the following outcomes:

- **SAFE TO APPROVE:** Configured validation checks passed.
- **HUMAN REVIEW REQUIRED:** Important information is missing or inconsistent.
- **DUPLICATE INVOICE – HUMAN REVIEW REQUIRED:** The invoice has already been recorded.

These results support human decision-making and do not replace final approval.

## &#x20;Testing

The project has been tested using five core scenarios.

| Test ID | Test Scenario                              | Result |
| ------- | ------------------------------------------ | ------ |
| TC-01   | Digital PDF text extraction                | Pass   |
| TC-02   | Gemini AI structured extraction            | Pass   |
| TC-03   | Duplicate invoice detection                | Pass   |
| TC-04   | Scanned PDF OCR extraction                 | Pass   |
| TC-05   | Incomplete invoice and duplicate re-upload | Pass   |

See the detailed test documentation:

- [Verification Log](docs/verification_log.md)
- [Questions & Assumptions](docs/questions_and_assumptions.md)

## &#x20;Limitations

- OCR accuracy depends on document quality and layout.
- AI extraction may require manual correction.
- Tax calculations depend on configured assumptions.
- Missing information may prevent reliable duplicate matching.
- Duplicate detection does not determine whether an invoice has been paid.
- Human review is necessary for uncertain or incomplete invoices.

## &#x20;Future Improvements

- More advanced OCR and table extraction.
- Support for additional invoice formats.
- Configurable tax rules.
- Invoice approval workflow.
- Payment-status tracking.
- Reviewer authentication and role-based access.
- Audit logging and reporting.
- Automated test coverage.

## &#x20;Security Considerations

- Gemini API credentials are stored in environment variables.
- Sensitive configuration files are excluded from version control.
- Invoice data is stored locally in SQLite in the current implementation.
- Production deployment would require additional access controls, secure storage and privacy safeguards.

## &#x20;Author

**Md Azam**

B.Sc. Computer Science | Python | AI | Data Engineering

GitHub: [https://github.com/MD5680](https://github.com/MD5680)

---

## &#x20;Disclaimer

This application is a prototype developed for invoice extraction and verification. Its outputs are intended to assist human reviewers and should not be treated as automatic financial approval.
