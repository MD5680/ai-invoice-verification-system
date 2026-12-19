
import hashlib
import sqlite3
from pathlib import Path

# Store the database in the main project folder.
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_DIR / "invoices.db"

# --------------------------------------------------
# 1. DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    return sqlite3.connect(DATABASE_PATH)

# --------------------------------------------------
# 2. CREATE DATABASE TABLE
# --------------------------------------------------

def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT,
                invoice_number TEXT,
                file_hash TEXT NOT NULL UNIQUE,
                total_due TEXT,
                invoice_date TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_vendor_invoice
            ON invoices(vendor_name, invoice_number)
        """)

# --------------------------------------------------
# 3. NORMALIZE TEXT
# --------------------------------------------------

def normalize_text(value):

    if value is None:
        return None

    normalized = " ".join(str(value).strip().lower().split())

    return normalized if normalized else None

# --------------------------------------------------
# 4. GENERATE FILE HASH
# --------------------------------------------------

def generate_file_hash(file_bytes):

    return hashlib.sha256(file_bytes).hexdigest()

# --------------------------------------------------
# 5. CHECK FOR DUPLICATE AND SAVE
# --------------------------------------------------

def check_and_save_invoice(invoice_data, file_bytes):
    """
    Check whether an invoice already exists.

    Detection methods:
    1. Exact uploaded-file hash.
    2. Matching normalized vendor name and invoice number.

    A new invoice is saved only when no duplicate is found.
    """

    initialize_database()

    file_hash = generate_file_hash(file_bytes)

    vendor_name = normalize_text(
        invoice_data.get("vendor_name")
    )

    invoice_number = normalize_text(
        invoice_data.get("invoice_number")
    )

    total_due = invoice_data.get("total_due")
    invoice_date = invoice_data.get("invoice_date")

    with get_connection() as connection:

        # Start a write transaction to avoid two simultaneous
        # uploads both being saved as new invoices.
        connection.execute("BEGIN IMMEDIATE")

        # ------------------------------------------
        # CHECK 1: EXACT FILE DUPLICATE
        # ------------------------------------------

        existing_file = connection.execute(
            """
            SELECT id, vendor_name, invoice_number
            FROM invoices
            WHERE file_hash = ?
            """,
            (file_hash,)
        ).fetchone()

        if existing_file:

            return {
                "is_duplicate": True,
                "duplicate_type": "Exact file match",
                "message": (
                    "This exact invoice file has already "
                    f"been recorded (record ID: {existing_file[0]})."
                ),
                "record_id": existing_file[0]
            }

        # ------------------------------------------
        # CHECK 2: VENDOR + INVOICE NUMBER
        # ------------------------------------------

        if vendor_name and invoice_number:

            existing_invoice = connection.execute(
                """
                SELECT id, total_due, invoice_date
                FROM invoices
                WHERE LOWER(TRIM(vendor_name)) = ?
                AND LOWER(TRIM(invoice_number)) = ?
                """,
                (vendor_name, invoice_number)
            ).fetchone()

            if existing_invoice:

                return {
                    "is_duplicate": True,
                    "duplicate_type": "Vendor and invoice number match",
                    "message": (
                        "An invoice with this vendor name and "
                        "invoice number already exists "
                        f"(record ID: {existing_invoice[0]})."
                    ),
                    "record_id": existing_invoice[0]
                }

        # ------------------------------------------
        # SAVE NEW INVOICE
        # ------------------------------------------

        cursor = connection.execute(
            """
            INSERT INTO invoices (
                vendor_name,
                invoice_number,
                file_hash,
                total_due,
                invoice_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                vendor_name,
                invoice_number,
                file_hash,
                str(total_due) if total_due is not None else None,
                str(invoice_date) if invoice_date is not None else None
            )
        )

        return {
            "is_duplicate": False,
            "duplicate_type": None,
            "message": "New invoice recorded successfully.",
            "record_id": cursor.lastrowid
        }