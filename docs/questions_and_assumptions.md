# Questions & Assumptions
## AI Invoice Verification System

**Project:** AI Invoice Verification System  
**Challenge:** SmartDocs Associate Developer — Early Careers

---

## 1. Purpose

This document explains the assumptions, validation rules and design decisions used when developing the AI Invoice Verification System.

The system uses Gemini AI, Tesseract OCR, Python and SQLite to extract invoice information, identify potential duplicates and verify financial details.

The system is designed to assist human reviewers, not replace their approval decisions.

## 2. Questions and Design Decisions

### Q1. What happens when the vendor name is missing or unclear?

**Decision:**
- The system does not invent a vendor name.
- Generic placeholders such as "Company Name" and "Vendor Name" are treated as invalid vendor names.
- The missing value is represented as null.
- The invoice is flagged for human review.

**Reason:** Vendor identity is essential for invoice verification and duplicate identification.

### Q2. What happens when invoice dates are ambiguous?

**Decision:**
- Dates are converted to YYYY-MM-DD only when their meaning is clear.
- Ambiguous dates are represented as null.
- The extraction notes explain the uncertainty.

**Reason:** Incorrect dates can affect payment deadlines and invoice records.

### Q3. How are missing line-item amounts handled?

**Decision:**
- Missing amounts are not treated as zero.
- The AI extractor preserves missing values as null.
- Python validation flags incomplete line items.
- Human review is required before approval.

**Reason:** Treating missing amounts as zero could lead to incorrect financial verification.

### Q4. How does the system calculate the expected invoice total?

**Decision:**

The current implementation uses this calculation:

Expected Total = (Subtotal − Credit/Discount) + Tax

When a tax rate is available but the tax amount is missing, the system can calculate an expected tax amount for comparison.

**Example:**

- Subtotal: $10.00
- Credit: $1.00
- Tax rate: 8.20%

Taxable amount = $10.00 − $1.00 = $9.00

Calculated tax = $9.00 × 8.20% = $0.738

Rounded tax = $0.74

Expected total = $9.00 + $0.74 = **$9.74**

**Important assumptions:**
- The credit or discount reduces the taxable subtotal.
- The tax rate applies to the amount after the credit.
- Monetary calculations use Python Decimal to avoid ordinary floating-point rounding errors.
- This is a configurable validation assumption, not a universal tax rule.
- Actual tax treatment may differ depending on jurisdiction and invoice rules.

### Q5. How does duplicate invoice detection work?

**Decision:**

The system uses SQLite and two duplicate-identification methods:

1. File hash comparison using SHA-256 to identify identical uploaded files.
2. Normalized vendor name and invoice number comparison to identify potential duplicates with different file contents.

**Reason:** The same invoice may be submitted more than once, sometimes with a different filename or file format.

**Limitation:** If vendor information or invoice number is missing, reliable vendor-and-invoice-number matching may not be possible.

Duplicate detection does not establish whether an invoice has already been paid.

### Q6. What happens when an invoice is incomplete?

**Decision:**
- The system extracts available information.
- Missing or unclear fields are identified.
- Python validation checks the financial information.
- The invoice receives a HUMAN REVIEW REQUIRED status when important information is missing or inconsistent.

**Reason:** Incomplete invoices should not be automatically approved.

### Q7. Does the system automatically approve invoices?

**Decision:**

No. The system provides a verification recommendation.

- SAFE TO APPROVE means the configured checks passed.
- HUMAN REVIEW REQUIRED means a reviewer must investigate the invoice.
- Duplicate invoices are not considered safe to approve.

A human reviewer remains responsible for the final approval decision.

---

## 3. General Technical Assumptions

| Area | Assumption |
|---|---|
| Supported formats | PDF, PNG and JPG/JPEG |
| Digital PDFs | Text is extracted using PyMuPDF |
| Scanned documents | Tesseract OCR is used when a PDF page has no embedded text |
| AI extraction | Gemini returns structured JSON |
| Missing information | Represented as null |
| Financial calculations | Python Decimal |
| Duplicate records | SQLite database |
| Exact duplicate identification | SHA-256 file hashing |
| Human review | Required for incomplete or suspicious invoices |

## 4. Known Limitations and Future Improvements

1. Improve OCR accuracy for low-quality scans and complex invoice layouts.
2. Support more date formats and currencies.
3. Improve line-item extraction from complex tables.
4. Add configurable tax rules for different jurisdictions.
5. Add invoice approval and payment-status tracking.
6. Improve duplicate matching when invoice details are incomplete.
7. Add authentication and role-based access for reviewers.
8. Add an audit trail for reviewer decisions.

## 5. Conclusion

The system is designed with a cautious verification approach.

It extracts information when possible, avoids inventing missing values, checks financial consistency and identifies potential duplicate invoices.

Uncertain or incomplete invoices are sent for human review rather than being automatically approved.
