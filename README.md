# The Invoice That Almost Got Paid
**Challenge:** SmartDocs Associate Developer – Early Careers  
**Name:** Maniyar Mohammed Shahul

## The problem, in my words

The city council receives hundreds of supplier invoices every week in PDF and scanned image formats. Employees manually enter invoice details into the payment system, which can lead to human errors, duplicate payments, and incorrect data entry.

My goal was to develop an Invoice Review Assistant that uses OCR and automated validation to extract important invoice information, identify missing or incorrect details, and help employees decide which invoices are safe to approve and which require human verification.

## Questions I asked (and the answers), and questions I'd still ask

During the design process, I identified the following questions that would help understand the council's requirements.

**Questions to ask the council:**

1. Which invoice formats are commonly received (PDF, JPG, PNG, or scanned documents)?
2. Which currencies and date formats should the application support?
3. Should invoices be checked against existing supplier records?
4. What information is mandatory before approving an invoice?
5. Should the application integrate with the existing payment system?
6. How should duplicate invoices be identified?
7. Who is responsible for reviewing and approving invoices?

**Answers and assumptions:**

The prototype was developed using the information provided in the challenge. No additional answers from the council were available, so I proceeded with documented assumptions.

## Assumptions I made

- Invoices are provided in PDF and common image formats.
- Most invoices contain vendor names, invoice numbers, dates, line items, and totals.
- English is the primary invoice language.
- OCR can be used to extract text from scanned invoices.
- Missing or inconsistent information should be flagged for human review.
- Duplicate invoices should be identified using file information and vendor name with invoice number.
- A human clerk must verify the extracted information before recording approval.
- The prototype stores invoice history in a local SQLite database.
- The application does not automatically initiate payments.

## What I built and how to run it

I developed an **Invoice Review Assistant** using Python and Streamlit.

### Technologies used

- **Python:** Backend programming and invoice processing.
- **Streamlit:** User interface for uploading and reviewing invoices.
- **Tesseract OCR:** Extracting text from scanned invoices and images.
- **PyMuPDF:** Extracting text from PDF documents.
- **Pillow:** Image processing.
- **Pandas:** Managing extracted invoice information.
- **SQLite:** Storing invoice review history.

### Key features

1. **Invoice Upload:** Allows users to upload PDF, JPG, and PNG invoices.
2. **Text Extraction:** Extracts invoice information using PDF text extraction and OCR.
3. **Data Identification:** Identifies vendor name, invoice number, invoice date, due date, subtotal, tax, and total.
4. **Line Item Extraction:** Identifies candidate invoice line items and their amounts.
5. **Invoice Validation:** Flags missing fields, invalid totals, and calculation inconsistencies.
6. **Duplicate Detection:** Checks for previously recorded files and matching vendor and invoice numbers.
7. **Human Verification:** Allows the clerk to review and correct extracted information before recording approval.
8. **Invoice History:** Stores reviewed invoice information in SQLite.

### How to run the project

**Step 1:** Clone the GitHub repository.

```bash
git clone https://github.com/YOUR-USERNAME/invoice-review-assistant.git
```

**Step 2:** Open the project folder.

```bash
cd invoice-review-assistant
```

**Step 3:** Create and activate a virtual environment.

```bash
python -m venv venv
venv\Scripts\activate
```

**Step 4:** Install the required dependencies.

```bash
pip install -r requirements.txt
```

**Step 5:** Install Tesseract OCR separately for scanned invoice processing.

**Step 6:** Run the application.

```bash
streamlit run app.py
```

The application will open in the browser at:

`http://localhost:8501`

## How I checked it works

I planned the following test cases to verify the application's functionality.

| Test Case | Input | Expected Result |
|---|---|---|
| Test 1 | Normal PDF invoice | Extract invoice details |
| Test 2 | Scanned PDF invoice | Extract text using OCR |
| Test 3 | JPG/PNG invoice | Read invoice information |
| Test 4 | Invoice with missing fields | Display validation warnings |
| Test 5 | Duplicate invoice | Display duplicate warning |

The verification process involves comparing extracted information with the original invoice, checking validation messages, and correcting inaccurate fields manually.

**Note:** Actual test results should be recorded after executing each test case.

## How I used AI tools

I used AI tools as development assistance during this challenge.

- To understand the problem statement and identify the main requirements.
- To explore suitable Python libraries for PDF processing and OCR.
- To get guidance on application structure and implementation.
- To understand invoice validation and duplicate detection approaches.
- To review code, troubleshoot errors, and improve documentation.

I reviewed the generated code and took responsibility for understanding and testing the implementation.

## What I'd do next with more time

If I had more time, I would improve the application with the following features:

1. Integrate an advanced AI-based document extraction system.
2. Add confidence scores for each extracted invoice field.
3. Improve line-item extraction and automatic calculation validation.
4. Integrate supplier verification and purchase order matching.
5. Add user authentication and role-based access control.
6. Implement secure cloud storage and audit logs.
7. Add invoice reports and CSV/Excel export functionality.
8. Improve the user interface and deploy the application online.
