# Invoice Review Assistant (SmartDocs Associate Developer Challenge) : Maniyar Mohammed Shahul

A small Python + Streamlit prototype that accepts PDF/image invoices, extracts likely fields using PDF text extraction and OCR, checks for missing fields and possible duplicates, and records a human-reviewed decision locally.

## 1. What this project does

- Upload PDF, PNG, JPG, JPEG, TIFF, or BMP invoice files.
- Extract text from text-based PDFs.
- Use Tesseract OCR for scanned PDFs and images.
- Attempt to identify vendor, invoice number, invoice date, due date, subtotal, tax, total, and candidate line-item rows.
- Flag missing required fields, non-positive totals, subtotal/tax/total mismatches, exact-file duplicates, and vendor + invoice-number duplicates.
- Let a clerk correct extracted values and record an approval only after confirming human review.
- Keep a local SQLite history in `invoices.db`.

## 2. Important assumptions and limitations

- This starter version uses deterministic regular expressions and OCR, not a trained AI model or an LLM. This makes it cheap and easy to run locally, but extraction quality depends heavily on invoice layout and scan quality.
- The vendor is initially guessed from the first meaningful lines. Verify it.
- Line items are candidate source lines containing monetary values; they are not guaranteed to be correctly segmented into quantity, unit price, and line total.
- Date formats and currency formats vary. Check the source invoice and correct fields.
- Subtotal + tax may not equal total when discounts, shipping, credits, or other charges exist. The app warns rather than assuming fraud.
- Duplicate detection is based on the local database only. It cannot detect invoices in the council's existing payment system.
- No bank-account verification, purchase-order matching, supplier onboarding, user login, role permissions, audit-grade immutable logs, or payment-system integration is included.
- The prototype must not initiate payments. A human clerk remains responsible for the decision.

## 3. Install prerequisites

### Python
Install Python 3.10 or newer from https://www.python.org/downloads/. During Windows installation, tick **Add Python to PATH**.

### Tesseract OCR
Tesseract is needed for scanned PDFs and image uploads.
- Windows: install the Tesseract OCR application from the UB Mannheim builds: https://github.com/UB-Mannheim/tesseract/wiki
- macOS: `brew install tesseract`
- Ubuntu/Debian: `sudo apt update && sudo apt install tesseract-ocr`

Check installation with:
```bash
tesseract --version
```
If Windows cannot find Tesseract, open `app.py`, uncomment the `pytesseract.pytesseract.tesseract_cmd` line near the top, and set it to your actual `tesseract.exe` path.

## 4. Run locally

Open a terminal in this project folder and run:

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS/Linux**
```bash
source .venv/bin/activate
```

Install packages:
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Start the app:
```bash
streamlit run app.py
```

Streamlit will show a local URL, usually `http://localhost:8501`. Open it in your browser.

## 5. Test it with at least five invoices

Create or collect five test files, with sensitive information removed:
1. A clean text-based PDF with all fields.
2. A scanned/photo PDF.
3. An image (JPG/PNG) invoice.
4. An invoice missing an invoice number or total.
5. A duplicate of test 1, or a second invoice with the same vendor + invoice number.

For each test, record:
- What fields were actually present on the invoice.
- What the app extracted.
- What was wrong or missing.
- Whether the app raised the expected warning.
- What you manually corrected.

Suggested verification log:

| Test | Input | Expected check | Actual result / notes |
|---|---|---|---|
| 1 | Clean PDF | Required fields extracted | Fill after running |
| 2 | Scanned PDF | OCR text extracted | Fill after running |
| 3 | JPG/PNG | OCR text extracted | Fill after running |
| 4 | Missing total/number | Human-review blocker shown | Fill after running |
| 5 | Duplicate | Duplicate warning shown | Fill after running |

Do not claim test results until you have run the tests and recorded what happened.

## 6. Suggested repository structure

```text
invoice-review-assistant/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── invoices.db          # created automatically when you run the app
```

## 7. Push to GitHub

1. Create a new GitHub repository, e.g. `invoice-review-assistant`.
2. Do not upload real supplier invoices or the local database.
3. In the project folder:
```bash
git init
git add app.py requirements.txt README.md .gitignore
git commit -m "Build invoice review assistant MVP"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/invoice-review-assistant.git
git push -u origin main
```
Replace `YOUR-USERNAME` with your GitHub username.

## 8. Free deployment

For a simple demo, Streamlit Community Cloud can deploy a public GitHub repository:
1. Push the project to GitHub.
2. Sign in at https://share.streamlit.io/ with GitHub.
3. Choose the repository, branch `main`, and main file `app.py`.
4. Deploy.

Note: OCR deployment may require installing the Tesseract system package in the hosting environment. If the host does not provide Tesseract, image/scanned-PDF OCR will fail. A local demo is the safest first milestone. Do not upload confidential invoices to a public demo.

## 9. Questions to ask the council / assumptions to document

Ask:
- Which invoice formats and languages are common?
- Which currencies and date formats are used?
- Is there a required purchase-order number, supplier ID, or tax ID?
- What amount thresholds require extra approval?
- What system holds the existing supplier/payment history?
- What is the expected retention period and who may view invoices?
- Should the tool integrate with the payment system, or only prepare data for a clerk?

Assumptions for this prototype:
- English-language invoices and common PDF/image formats.
- A clerk checks the original invoice before recording approval.
- The app stores only a local prototype history.
- Missing required fields and duplicates block the approval-record button.
- Any unclear or inconsistent result needs human review.

## 10. Next improvements

- Replace heuristic extraction with a document AI service or an LLM with strict JSON output and field-level confidence.
- Add structured line-item parsing and arithmetic validation.
- Match supplier and purchase-order records against a trusted council database.
- Add authentication, roles, audit logs, encryption, retention controls, and secure storage.
- Add a review queue and export to CSV/JSON.
