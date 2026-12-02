import hashlib
import re
import sqlite3
from datetime import datetime
from pathlib import Path

import fitz
import pandas as pd
import pytesseract
import streamlit as st
from PIL import Image

APP_DIR = Path(__file__).parent
DB_PATH = APP_DIR / "invoices.db"
UPLOAD_DIR = APP_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Windows users: if Tesseract is not on PATH, uncomment and adjust this line:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_hash TEXT UNIQUE,
                vendor TEXT,
                invoice_number TEXT,
                invoice_date TEXT,
                due_date TEXT,
                total REAL,
                status TEXT,
                reviewed_at TEXT
            )
        """)
        conn.commit()


def file_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def pdf_to_text(data: bytes) -> str:
    """Extract embedded PDF text; OCR pages that have little/no text."""
    chunks = []
    doc = fitz.open(stream=data, filetype="pdf")
    for page in doc:
        page_text = page.get_text("text").strip()
        if len(page_text) < 25:
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            image = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            page_text = pytesseract.image_to_string(image)
        chunks.append(page_text)
    return "\n".join(chunks)


def image_to_text(data: bytes) -> str:
    from io import BytesIO
    image = Image.open(BytesIO(data)).convert("RGB")
    return pytesseract.image_to_string(image)


def extract_text(filename: str, data: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        return pdf_to_text(data)
    if suffix in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}:
        return image_to_text(data)
    raise ValueError("Please upload a PDF, PNG, JPG, JPEG, TIFF, or BMP file.")


def find_first(patterns, text, flags=re.IGNORECASE | re.MULTILINE):
    for pattern in patterns:
        match = re.search(pattern, text, flags)
        if match:
            return re.sub(r"\s+", " ", match.group(1)).strip(" :#\t")
    return ""


def money_to_float(value):
    if not value:
        return None
    cleaned = value.replace(",", "").replace("$", "").replace("₹", "").replace("€", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def extract_invoice(text: str) -> dict:
    """Basic rules-based extraction. Always verify OCR output before approval."""
    vendor = ""
    lines = [re.sub(r"\s+", " ", x).strip() for x in text.splitlines() if x.strip()]
    # A practical starting heuristic: first meaningful non-label line.
    for line in lines[:8]:
        if len(line) >= 3 and not re.search(r"invoice|bill to|ship to|date|tax invoice", line, re.I):
            vendor = line[:100]
            break

    invoice_number = find_first([
        r"(?:invoice\s*(?:number|no\.?|#)|inv\s*#)\s*[:\-]?\s*([A-Z0-9][A-Z0-9/_\-]{1,})",
        r"(?:reference|ref)\s*(?:number|no\.?|#)?\s*[:\-]?\s*([A-Z0-9][A-Z0-9/_\-]{1,})"
    ], text)

    invoice_date = find_first([
        r"(?:invoice\s*date|date\s*of\s*invoice|date)\s*[:\-]?\s*([0-3]?\d[./\-][01]?\d[./\-](?:20)?\d{2}|(?:20)?\d{2}[./\-][01]?\d[./\-][0-3]?\d)"
    ], text)

    due_date = find_first([
        r"(?:due\s*date|payment\s*due)\s*[:\-]?\s*([0-3]?\d[./\-][01]?\d[./\-](?:20)?\d{2}|(?:20)?\d{2}[./\-][01]?\d[./\-][0-3]?\d)"
    ], text)

    def find_money(label_patterns):
        for pattern in label_patterns:
            m = re.search(pattern, text, re.I | re.M)
            if m:
                return money_to_float(m.group(1))
        return None

    subtotal = find_money([
        r"(?:sub\s*total|subtotal)\s*[: ]\s*(?:₹|Rs\.?|INR|\$)?\s*([\d,]+\.?\d{0,2})"
    ])
    tax = find_money([
        r"(?:total\s*tax|tax|GST|VAT)\s*[: ]\s*(?:₹|Rs\.?|INR|\$)?\s*([\d,]+\.?\d{0,2})"
    ])
    total = find_money([
        r"(?:grand\s*total|invoice\s*total|total\s*due|amount\s*due|total)\s*[: ]\s*(?:₹|Rs\.?|INR|\$)?\s*([\d,]+\.?\d{0,2})"
    ])

    # Simple line-item candidates: lines containing a description and at least one amount.
    item_rows = []
    for line in lines:
        if re.search(r"(subtotal|grand total|invoice total|amount due|tax|GST|VAT)", line, re.I):
            continue
        amounts = re.findall(r"(?:₹|Rs\.?|INR|\$)?\s*([0-9][\d,]*\.\d{2})", line)
        if amounts and len(line) > 8:
            item_rows.append({"Description / source line": line, "Amount found": money_to_float(amounts[-1])})
    # Keep the list manageable and avoid returning every footer number.
    item_rows = item_rows[:30]

    return {
        "vendor": vendor,
        "invoice_number": invoice_number,
        "invoice_date": invoice_date,
        "due_date": due_date,
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
        "line_items": item_rows,
        "raw_text": text
    }


def check_invoice(fields, digest):
    issues = []
    warnings = []
    for key, label in [
        ("vendor", "Vendor"),
        ("invoice_number", "Invoice number"),
        ("invoice_date", "Invoice date"),
        ("total", "Invoice total")
    ]:
        if not fields.get(key):
            issues.append(f"{label} could not be identified.")

    if fields.get("total") is not None and fields["total"] <= 0:
        issues.append("Invoice total must be greater than zero.")

    subtotal, tax, total = fields.get("subtotal"), fields.get("tax"), fields.get("total")
    if subtotal is not None and tax is not None and total is not None:
        expected = round(subtotal + tax, 2)
        if abs(expected - total) > 0.02:
            warnings.append(f"Subtotal + tax ({expected:.2f}) does not equal total ({total:.2f}). Check discounts, shipping, rounding, or extraction.")

    with sqlite3.connect(DB_PATH) as conn:
        if conn.execute("SELECT 1 FROM invoices WHERE file_hash = ?", (digest,)).fetchone():
            issues.append("This exact file has already been recorded.")
        if fields.get("vendor") and fields.get("invoice_number"):
            row = conn.execute(
                "SELECT id FROM invoices WHERE lower(vendor)=lower(?) AND lower(invoice_number)=lower(?)",
                (fields["vendor"], fields["invoice_number"])
            ).fetchone()
            if row:
                issues.append(f"Possible duplicate: this vendor and invoice number are already recorded (record #{row[0]}).")

    if not fields.get("line_items"):
        warnings.append("No line items were confidently detected. Review the original invoice manually.")

    return issues, warnings


def save_invoice(fields, digest):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO invoices
            (file_hash, vendor, invoice_number, invoice_date, due_date, total, status, reviewed_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            digest, fields["vendor"], fields["invoice_number"], fields["invoice_date"],
            fields["due_date"], fields["total"], "Approved after human review",
            datetime.now().isoformat(timespec="seconds")
        ))
        conn.commit()


st.set_page_config(page_title="Invoice Review Assistant", page_icon="🧾", layout="wide")
init_db()

st.title("🧾 Invoice Review Assistant")
st.write("Upload an invoice, review extracted information, and check for missing fields or possible duplicates.")
st.info("This is a rules-based starter project, not an autonomous payment system. Never pay an invoice based only on OCR output.")

uploaded = st.file_uploader("Upload an invoice", type=["pdf", "png", "jpg", "jpeg", "tif", "tiff", "bmp"])

if uploaded:
    data = uploaded.getvalue()
    digest = file_sha256(data)

    with st.spinner("Reading the invoice..."):
        try:
            raw_text = extract_text(uploaded.name, data)
            extracted = extract_invoice(raw_text)
        except Exception as exc:
            st.error(f"Could not read this file: {exc}")
            st.caption("For scanned PDFs and images, install the Tesseract OCR application. See README.")
            st.stop()

    st.subheader("1. Extracted fields — please correct anything inaccurate")
    left, right = st.columns(2)
    with left:
        vendor = st.text_input("Vendor / supplier", extracted["vendor"])
        invoice_number = st.text_input("Invoice number", extracted["invoice_number"])
        invoice_date = st.text_input("Invoice date", extracted["invoice_date"])
        due_date = st.text_input("Due date", extracted["due_date"])
    with right:
        subtotal = st.number_input("Subtotal", min_value=0.0, value=float(extracted["subtotal"] or 0.0), step=0.01)
        tax = st.number_input("Tax", min_value=0.0, value=float(extracted["tax"] or 0.0), step=0.01)
        total = st.number_input("Invoice total", min_value=0.0, value=float(extracted["total"] or 0.0), step=0.01)

    fields = {
        "vendor": vendor.strip(),
        "invoice_number": invoice_number.strip(),
        "invoice_date": invoice_date.strip(),
        "due_date": due_date.strip(),
        "subtotal": subtotal if extracted["subtotal"] is not None else None,
        "tax": tax if extracted["tax"] is not None else None,
        "total": total if extracted["total"] is not None or total > 0 else None,
        "line_items": extracted["line_items"]
    }

    st.subheader("2. Line items found")
    if extracted["line_items"]:
        st.dataframe(pd.DataFrame(extracted["line_items"]), use_container_width=True, hide_index=True)
    else:
        st.warning("No line items were detected. Check the invoice manually.")

    st.subheader("3. Checks")
    issues, warnings = check_invoice(fields, digest)
    if issues:
        for issue in issues:
            st.error(issue)
    if warnings:
        for warning in warnings:
            st.warning(warning)
    if not issues and not warnings:
        st.success("No automatic checks failed. Human review is still required.")

    with st.expander("Show OCR text (use this to verify extraction)"):
        st.text(raw_text[:15000] if raw_text else "No text was detected.")

    st.subheader("4. Human decision")
    st.write("Compare every field with the original invoice. Check supplier identity, bank details, purchase order, approvals, and policy outside this prototype.")
    confirmed = st.checkbox("I compared the extracted fields with the original invoice and reviewed the warnings.")
    if st.button("Record approval after my review", type="primary", disabled=bool(issues) or not confirmed):
        try:
            save_invoice(fields, digest)
            st.success("Review recorded in the local invoice database.")
        except sqlite3.IntegrityError:
            st.error("This invoice file has already been recorded.")

st.divider()
st.subheader("Previously recorded invoices")
with sqlite3.connect(DB_PATH) as conn:
    history = pd.read_sql_query(
        "SELECT vendor, invoice_number, invoice_date, total, status, reviewed_at FROM invoices ORDER BY id DESC",
        conn
    )
if history.empty:
    st.caption("No invoices have been recorded yet.")
else:
    st.dataframe(history, use_container_width=True, hide_index=True)
