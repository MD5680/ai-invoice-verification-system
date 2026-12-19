
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


# --------------------------------------------------
# 1. CONVERT VALUES TO DECIMAL
# --------------------------------------------------

def to_decimal(value):
    """
    Convert extracted invoice values into Decimal.
    Supports values such as 10, '10.00', '$10.00'.
    Returns None for missing or invalid values.
    """

    if value is None or value == "":
        return None

    try:
        cleaned_value = (
            str(value)
            .replace(",", "")
            .replace("$", "")
            .strip()
        )

        return Decimal(cleaned_value)

    except (InvalidOperation, ValueError):
        return None


# --------------------------------------------------
# 2. ROUND MONEY VALUES
# --------------------------------------------------

def money(value):
    """
    Round monetary values to two decimal places.
    """

    return value.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


# --------------------------------------------------
# 3. CONVERT TAX RATE
# --------------------------------------------------

def parse_tax_rate(value):
    """
    Supports:
        '8.20%' -> 0.082
        8.2     -> 0.082
        0.082   -> 0.082
    """

    if value is None or value == "":
        return None

    if isinstance(value, str) and "%" in value:

        rate = to_decimal(
            value.replace("%", "").strip()
        )

        if rate is not None:
            return rate / Decimal("100")

        return None

    rate = to_decimal(value)

    if rate is not None and rate > 1:
        rate = rate / Decimal("100")

    return rate


# --------------------------------------------------
# 4. INVOICE VALIDATION
# --------------------------------------------------

def validate_invoice(invoice):
    """
    Independently validate extracted invoice information.

    Returns:
        status
        expected_total
        checks
    """

    if not isinstance(invoice, dict):
        raise ValueError("Invoice data must be a dictionary.")

    checks = []
    review_required = False

    def add_check(name, passed, details):

        nonlocal review_required

        checks.append({
            "check": name,
            "status": "PASS" if passed else "REVIEW",
            "details": details
        })

        if not passed:
            review_required = True

    # ------------------------------------------
    # 5. REQUIRED FIELD CHECKS
    # ------------------------------------------

    required_fields = {
        "Vendor name": invoice.get("vendor_name"),
        "Invoice number": invoice.get("invoice_number"),
        "Invoice date": invoice.get("invoice_date"),
        "Subtotal": invoice.get("subtotal"),
        "Total due": invoice.get("total_due")
    }

    for field_name, value in required_fields.items():

        available = (
            value is not None
            and str(value).strip() != ""
        )

        add_check(
            f"{field_name} availability",
            available,
            "Information found."
            if available
            else f"{field_name} is missing."
        )

    # ------------------------------------------
    # 6. FINANCIAL VALUE EXTRACTION
    # ------------------------------------------

    subtotal = to_decimal(invoice.get("subtotal"))

    credit = to_decimal(
        invoice.get("credit_or_discount")
    )

    # Correctly handle percentage strings
    tax_rate = parse_tax_rate(
        invoice.get("tax_rate")
    )

    tax_amount = to_decimal(
        invoice.get("tax_amount")
    )

    total_due = to_decimal(
        invoice.get("total_due")
    )

    # A missing credit is treated as zero for
    # calculation, but flagged for human review.
    if credit is None:

        credit = Decimal("0")

        add_check(
            "Credit / discount availability",
            False,
            "Credit or discount information is missing."
        )

    else:

        add_check(
            "Credit / discount availability",
            True,
            "Credit or discount information found."
        )

    # ------------------------------------------
    # 7. LINE ITEM VALIDATION
    # ------------------------------------------

    line_items = invoice.get("line_items") or []

    if not isinstance(line_items, list):

        line_items = []

        add_check(
            "Line items",
            False,
            "Line items have an invalid format."
        )

    elif not line_items:

        add_check(
            "Line items",
            False,
            "No line items were extracted."
        )

    else:

        all_amounts_available = True
        line_item_total = Decimal("0")
        line_item_calculations_valid = True

        for item in line_items:

            if not isinstance(item, dict):
                all_amounts_available = False
                line_item_calculations_valid = False
                continue

            description = item.get(
                "description", "Unknown"
            )

            quantity = to_decimal(
                item.get("quantity")
            )

            unit_price = to_decimal(
                item.get("unit_price")
            )

            amount = to_decimal(
                item.get("amount")
            )

            if amount is None:

                all_amounts_available = False
                continue

            if amount < 0:
                line_item_calculations_valid = False

            line_item_total += amount

            if quantity is not None and unit_price is not None:

                if quantity < 0 or unit_price < 0:

                    line_item_calculations_valid = False

                    add_check(
                        f"Line item: {description}",
                        False,
                        "Negative quantity or unit price found."
                    )

                    continue

                expected_amount = money(
                    quantity * unit_price
                )

                if money(amount) != expected_amount:

                    line_item_calculations_valid = False

                    add_check(
                        f"Line item: {description}",
                        False,
                        f"Extracted amount {money(amount)} "
                        f"does not match calculated amount "
                        f"{expected_amount}."
                    )

        add_check(
            "Line-item amounts available",
            all_amounts_available,
            "All line-item amounts are available."
            if all_amounts_available
            else "One or more line-item amounts are missing."
        )

        if all_amounts_available and subtotal is not None:

            amounts_match = (
                money(line_item_total) == money(subtotal)
            )

            add_check(
                "Line-item total vs subtotal",
                amounts_match,
                f"Line-item total: {money(line_item_total)}; "
                f"invoice subtotal: {money(subtotal)}."
            )

        if all_amounts_available:

            add_check(
                "Line-item calculations",
                line_item_calculations_valid,
                "Line-item amounts are consistent with "
                "their quantities and unit prices."
                if line_item_calculations_valid
                else "One or more line-item calculations "
                "are inconsistent."
            )

    # ------------------------------------------
    # 8. CREDIT VALIDATION
    # ------------------------------------------

    credit_valid = (
        subtotal is not None
        and credit >= 0
        and credit <= subtotal
    )

    add_check(
        "Credit / discount",
        credit_valid,
        "Credit is within the subtotal."
        if credit_valid
        else "Credit is negative, exceeds subtotal, "
             "or subtotal is unavailable."
    )

    # ------------------------------------------
    # 9. TAX RATE VALIDATION
    # ------------------------------------------

    tax_rate_valid = (
        tax_rate is not None
        and Decimal("0") <= tax_rate <= Decimal("1")
    )

    add_check(
        "Tax rate",
        tax_rate_valid,
        "Tax rate is available and valid."
        if tax_rate_valid
        else "Tax rate is missing or invalid."
    )

    # ------------------------------------------
    # 10. TAX AMOUNT VALIDATION
    # ------------------------------------------

    add_check(
        "Tax amount availability",
        tax_amount is not None,
        "Tax amount is explicitly available."
        if tax_amount is not None
        else "Tax amount is missing; manual review is needed."
    )

    # ------------------------------------------
    # 11. INDEPENDENT TOTAL CALCULATION
    # ------------------------------------------

    expected_total = None

    if (
        subtotal is not None
        and tax_rate_valid
        and credit_valid
    ):

        # Assumption:
        # Credit reduces the taxable subtotal.
        taxable_amount = subtotal - credit

        expected_tax = money(
            taxable_amount * tax_rate
        )

        expected_total = money(
            taxable_amount + expected_tax
        )

        if tax_amount is not None:

            tax_matches = (
                money(tax_amount) == expected_tax
            )

            add_check(
                "Tax calculation",
                tax_matches,
                f"Extracted tax: {money(tax_amount)}; "
                f"calculated tax: {expected_tax}."
            )

        else:

            add_check(
                "Tax calculation",
                False,
                f"Calculated tax is {expected_tax}, "
                "but the invoice does not explicitly "
                "provide a tax amount."
            )

        if total_due is not None:

            total_matches = (
                money(total_due) == expected_total
            )

            add_check(
                "Final total calculation",
                total_matches,
                f"Invoice total: {money(total_due)}; "
                f"calculated total: {expected_total}."
            )

        else:

            add_check(
                "Final total calculation",
                False,
                "Invoice total is unavailable."
            )

    else:

        add_check(
            "Independent total calculation",
            False,
            "Cannot calculate the expected total because "
            "required financial information is missing."
        )

    # ------------------------------------------
    # 12. FINAL VERIFICATION RESULT
    # ------------------------------------------

    status = (
        "HUMAN REVIEW REQUIRED"
        if review_required
        else "SAFE TO APPROVE"
    )

    return {
        "status": status,

        "expected_total": (
            str(expected_total)
            if expected_total is not None
            else None
        ),

        "checks": checks
    }


