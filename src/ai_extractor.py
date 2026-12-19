
import json
import re

from google import genai


# --------------------------------------------------
# 1. GEMINI CONFIGURATION
# --------------------------------------------------

MODEL_NAME = "gemini-3.5-flash-lite"


# --------------------------------------------------
# 2. EXPECTED INVOICE STRUCTURE
# --------------------------------------------------

EXPECTED_FIELDS = {
    "vendor_name": None,
    "vendor_address": None,
    "invoice_number": None,
    "purchase_order_number": None,
    "invoice_date": None,
    "due_date": None,
    "currency": None,
    "line_items": [],
    "subtotal": None,
    "credit_or_discount": None,
    "tax_rate": None,
    "tax_amount": None,
    "total_due": None,
    "extraction_notes": []
}


LINE_ITEM_FIELDS = [
    "description",
    "quantity",
    "unit_price",
    "amount"
]


PLACEHOLDERS = {
    "-",
    "n/a",
    "na",
    "not available",
    "not found",
    "null",
    "none",
    "company name",
    "vendor name",
    "your company",
    "insert company name",
    "enter company name"
}


# --------------------------------------------------
# 3. CLEAN EXTRACTED VALUES
# --------------------------------------------------

def clean_value(value):
    """
    Convert blank and generic placeholder values into None.
    Preserve valid numeric values, including zero.
    """

    if value is None:
        return None

    if isinstance(value, str):

        value = value.strip()

        if not value:
            return None

        if value.lower() in PLACEHOLDERS:
            return None

    return value


# --------------------------------------------------
# 4. NORMALIZE GEMINI RESPONSE
# --------------------------------------------------

def normalize_invoice_data(data):
    """
    Ensure Gemini output follows the expected structure.
    """

    if not isinstance(data, dict):
        raise ValueError(
            "Gemini response must be a JSON object."
        )

    invoice_data = EXPECTED_FIELDS.copy()

    # Copy only recognized fields.
    for field in EXPECTED_FIELDS:

        if field in data:
            invoice_data[field] = data[field]

    # Clean ordinary invoice fields.
    for field in EXPECTED_FIELDS:

        if field not in (
            "line_items",
            "extraction_notes"
        ):

            invoice_data[field] = clean_value(
                invoice_data[field]
            )

    # --------------------------------------------------
    # CLEAN LINE ITEMS
    # --------------------------------------------------

    raw_items = invoice_data.get("line_items")

    if not isinstance(raw_items, list):
        raw_items = []

    cleaned_items = []

    for item in raw_items:

        if not isinstance(item, dict):
            continue

        cleaned_item = {}

        for field in LINE_ITEM_FIELDS:

            cleaned_item[field] = clean_value(
                item.get(field)
            )

        # Ignore completely empty rows.
        if any(
            value is not None
            for value in cleaned_item.values()
        ):

            cleaned_items.append(cleaned_item)

    invoice_data["line_items"] = cleaned_items

    # --------------------------------------------------
    # CLEAN EXTRACTION NOTES
    # --------------------------------------------------

    notes = invoice_data.get("extraction_notes")

    if not isinstance(notes, list):
        notes = []

    invoice_data["extraction_notes"] = [
        str(note).strip()
        for note in notes
        if note is not None and str(note).strip()
    ]

    return invoice_data


# --------------------------------------------------
# 5. GEMINI INVOICE EXTRACTION
# --------------------------------------------------

def extract_invoice_data(invoice_text, api_key):
    """
    Extract structured invoice information using Gemini.

    Supports:
    - Vendor information
    - Invoice and PO numbers
    - Invoice dates
    - Line items
    - Subtotal and discounts
    - Tax information
    - Final payable amount
    - Extraction notes
    """

    if not invoice_text or not invoice_text.strip():

        raise ValueError(
            "No invoice text was provided."
        )

    if not api_key or not api_key.strip():

        raise ValueError(
            "Gemini API key is missing."
        )

    client = genai.Client(
        api_key=api_key
    )

    # --------------------------------------------------
    # EXTRACTION PROMPT
    # --------------------------------------------------

    prompt = f"""
You are an accurate and careful invoice data extraction assistant.

Your task is to extract structured information from the
complete invoice text supplied below.

The invoice may contain multiple pages and may have been
processed using OCR.

IMPORTANT EXTRACTION RULES:

GENERAL RULES:

1. Read the entire invoice text, including all pages.

2. Extract only information explicitly supported by the invoice.

3. Never invent, assume, estimate, or guess missing values.

4. Use JSON null for missing, blank, unclear, or unavailable values.

5. A dash (-), blank cell, or missing amount must be null,
   NOT zero.

6. Return zero only when the invoice explicitly shows 0 or 0.00.

7. If OCR text is corrupted or ambiguous, do not guess.
   Use null and explain the problem in extraction_notes.

VENDOR INFORMATION:

8. Identify the vendor as the company or person ISSUING
   the invoice, not the customer in the Bill To section.

9. Do not treat generic placeholders such as "Company Name",
   "Vendor Name", or "Your Company" as actual vendor names.

10. Extract the vendor's address, not the customer's address.

INVOICE INFORMATION:

11. Preserve invoice numbers and purchase order numbers as text.

12. Return dates in YYYY-MM-DD format when unambiguous.

13. If a date is ambiguous, use null and explain why.

LINE ITEMS:

14. Extract every actual line item separately.

15. For each line item, extract:
    - description
    - quantity
    - unit_price
    - amount

16. Preserve line-item descriptions as written.

17. Do not create line items from table headings or blank rows.

18. Do not confuse unit price with line-item amount.

19. If the amount column contains a dash or blank,
    return null for amount.

20. Do not calculate a missing line-item amount by
    multiplying quantity by unit price.

FINANCIAL INFORMATION:

21. Extract subtotal, credit/discount, tax rate,
    tax amount, and total due separately.

22. Do not calculate missing amounts, taxes, subtotals,
    discounts, or totals.

23. Extract numeric values without currency symbols
    or thousands separators.

24. Preserve negative amounts when explicitly shown.

25. Identify the FINAL PAYABLE AMOUNT.

The final payable amount may appear under any of these labels:

- Total Due
- Balance Due
- Amount Due
- Grand Total
- Total Payable
- Invoice Total
- Final Total
- Net Payable
- Amount Payable

26. If one of these labels is present, extract the amount
    directly associated with that label.

27. For example, if the invoice says:

    Subtotal: $10.00
    Credit: $1.00
    Tax: 8.20%
    Balance Due: $9.74

    Extract:
    subtotal = 10.00
    credit_or_discount = 1.00
    tax_rate = 8.20
    total_due = 9.74

28. Do not confuse subtotal, tax, credit, or discount
    with the final payable amount.

29. Do not calculate total_due if it is not explicitly printed.

30. If multiple possible final totals appear and the correct
    payable amount is unclear, use null and explain in notes.

EXTRACTION NOTES:

31. Record important missing, ambiguous, or contradictory
    information in extraction_notes.

32. Do not add notes for ordinary fields that are correctly
    extracted.

33. Return only valid JSON. Do not include Markdown,
    explanations, or text outside the JSON object.

RETURN EXACTLY THIS JSON STRUCTURE:

{{
    "vendor_name": null,
    "vendor_address": null,
    "invoice_number": null,
    "purchase_order_number": null,
    "invoice_date": null,
    "due_date": null,
    "currency": null,
    "line_items": [
        {{
            "description": null,
            "quantity": null,
            "unit_price": null,
            "amount": null
        }}
    ],
    "subtotal": null,
    "credit_or_discount": null,
    "tax_rate": null,
    "tax_amount": null,
    "total_due": null,
    "extraction_notes": []
}}

INVOICE TEXT:

{invoice_text}
"""

    # --------------------------------------------------
    # SEND REQUEST TO GEMINI
    # --------------------------------------------------

    try:

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config={
                "response_mime_type": "application/json"
            }
        )

        if not response.text:

            raise ValueError(
                "Gemini returned an empty response."
            )

        result_text = response.text.strip()

        # --------------------------------------------------
        # REMOVE MARKDOWN CODE FENCES
        # --------------------------------------------------

        result_text = re.sub(
            r"^```(?:json)?\s*",
            "",
            result_text,
            flags=re.IGNORECASE
        )

        result_text = re.sub(
            r"\s*```$",
            "",
            result_text
        )

        # --------------------------------------------------
        # PARSE JSON
        # --------------------------------------------------

        invoice_data = json.loads(
            result_text
        )

        # --------------------------------------------------
        # NORMALIZE DATA
        # --------------------------------------------------

        return normalize_invoice_data(
            invoice_data
        )

    except json.JSONDecodeError as error:

        raise ValueError(
            "Gemini returned invalid JSON. "
            f"Details: {error}"
        ) from error

    except Exception as error:

        raise RuntimeError(
            f"Invoice extraction failed: {error}"
        ) from error
