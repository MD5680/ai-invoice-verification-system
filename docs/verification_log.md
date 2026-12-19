# Verification Log
## AI Invoice Verification System

**Project:** AI Invoice Verification System  
**Challenge:** SmartDocs Associate Developer — Early Careers  
**Verification Date:** 19 December 2026  
**Status:** Five test scenarios documented

---

## 1. Test Summary

| Test ID | Test Scenario | Result |
|---|---|---|
| TC-01 | Digital PDF invoice text extraction | PASS |
| TC-02 | Gemini AI structured invoice extraction | PASS |
| TC-03 | Duplicate invoice detection | PASS |
| TC-04 | Scanned PDF OCR extraction | PASS |
| TC-05 | Incomplete invoice and duplicate re-upload | PASS |

*PASS means the expected system behaviour was observed. It does not mean every invoice field was extracted correctly.*

---

## 2. Detailed Test Cases

### TC-01: Digital PDF Text Extraction

**Objective:** Verify that the system can extract embedded text from a digital PDF invoice.

**Input:** A digital PDF invoice.

**Expected Result:**
- The PDF should be opened successfully.
- Embedded text should be extracted.
- The extracted content should be displayed in the application.

**Actual Result:** The system successfully extracted and displayed invoice text.

**Status:** PASS

### TC-02: Gemini AI Invoice Extraction

**Objective:** Verify that Gemini AI can convert extracted invoice text into structured information.

**Input:** Extracted invoice text containing vendor information, invoice number, dates, line items and financial details.

**Expected Result:**
- Gemini should return structured JSON.
- Invoice fields should follow the expected schema.
- Missing or unclear values should be represented as null.
- Extraction notes should explain uncertain information.

**Actual Result:** Gemini successfully returned structured invoice information. The application displayed extracted fields, line items and extraction notes. Some fields were correctly left missing when the invoice did not provide reliable information.

**Status:** PASS

### TC-03: Duplicate Invoice Detection

**Objective:** Verify that the system identifies an invoice that has already been submitted.

**Input:** Upload the same invoice file twice.

**Expected Result:**
- The first upload should be recorded as a new invoice.
- The second upload should be identified as a duplicate.
- The system should prevent the duplicate from being treated as safe to approve.

**Actual Result:** The first upload was recorded successfully. On the second upload, the application displayed a duplicate invoice warning and identified the existing record.

**Status:** PASS

### TC-04: Scanned PDF OCR Extraction

**Objective:** Verify that the system can extract text from a scanned PDF without embedded digital text.

**Input:** A scanned-style PDF invoice (`scanned_invoice_test.pdf`).

**Expected Result:**
- The PDF should contain no embedded text.
- The application should use Tesseract OCR.
- Recognized text should be displayed in the invoice text extraction section.

**Actual Result:** The PDF was checked using PyMuPDF, which returned an empty text result (`''`). The invoice was then uploaded into the Streamlit application. OCR successfully extracted readable invoice content, which was displayed in the application.

**Status:** PASS

### TC-05: Incomplete Invoice and Duplicate Re-upload

**Objective:** Verify that the system flags incomplete invoices for human review and detects repeated submissions.

**Input:** An incomplete invoice containing missing vendor information and line-item amounts, along with some available financial information.

**Expected Result:**
- Gemini should extract only supported information.
- Missing fields should not be invented.
- Python validation should identify incomplete or inconsistent financial information.
- The invoice should receive a human-review status.
- Uploading the same invoice again should trigger duplicate detection.

**Actual Result:**
- The first upload was recorded as a new invoice.
- The vendor name was identified as a generic placeholder and left missing.
- Missing line-item amounts were flagged.
- The system displayed `HUMAN REVIEW REQUIRED`.
- The second upload was identified as a duplicate.
- The system displayed `DUPLICATE INVOICE - HUMAN REVIEW REQUIRED`.

**Status:** PASS

---

## 3. Overall Verification Results

The application demonstrated the following capabilities:

1. Digital PDF text extraction.
2. AI-powered structured invoice extraction using Gemini.
3. Duplicate invoice detection using SQLite.
4. Scanned PDF text extraction using Tesseract OCR.
5. Financial validation using Python.
6. Identification of incomplete invoices requiring human review.

## 4. Known Limitations

- OCR accuracy depends on scan quality, resolution and document clarity.
- AI extraction may not identify every field correctly.
- Generic vendor placeholders are not treated as valid vendor names.
- Missing financial values require manual verification.
- Duplicate detection does not establish whether an invoice has already been paid.
- Tax calculations depend on the assumptions implemented in the validation logic.

## 5. Conclusion

All five documented test scenarios demonstrated the intended system behaviour.

The application combines OCR, Gemini AI, SQLite duplicate detection and Python financial validation to help identify potentially problematic invoices.

The system does not automatically approve uncertain invoices. It flags incomplete, duplicate or inconsistent records for human review.
