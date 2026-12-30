# Document OCR pipeline

A local computer-vision project that turns document images into OCR text, bounding boxes, word confidence scores and structured invoice fields. It uses Pillow for image preprocessing and Tesseract for recognition; no hosted OCR or API key is required.

## Quick start

Python 3.10+ and Tesseract with English language data are required. Install Tesseract from your OS package manager (for example, `brew install tesseract` on macOS or `apt install tesseract-ocr` on Ubuntu).

```bash
git clone https://github.com/harikrishnareddyk29-commits/ocr-cv-pipeline.git
cd ocr-cv-pipeline
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python examples/generate_invoice.py invoice.png
python ocr.py invoice.png
python -m unittest discover -s tests -v
python evaluate.py
```

Example fields from the synthetic invoice:

```json
{
  "invoice_number": "INV-12345",
  "date": "2025-01-31",
  "total": "$1,234.56"
}
```

The full result includes recognized text, individual word coordinates in the preprocessed image, and the mean Tesseract word confidence. Missing fields are returned as null. Confidence is not a calibrated probability of correctness.

## Architecture

```mermaid
flowchart LR
  I[Document image] --> P[Grayscale, contrast, resize]
  P --> O[Tesseract OCR]
  O --> T[Text and word boxes]
  T --> F[Invoice field extraction]
  F --> J[JSON output]
```

## Evaluation and limitations

`python evaluate.py` generates a synthetic invoice and reports exact matches on three fields and measured processing time. Unit tests cover missing fields, subtotal handling, TSV parsing and image preprocessing; an integration test runs real Tesseract when installed. The synthetic example is only a smoke test, not accuracy evidence across real invoices.

Current scope: PNG/JPEG/TIFF/BMP/WebP first-frame images, local OCR and rule-based English invoice parsing. This is not a trained CNN, a handwriting model, a KYC verification system or a hosted API. Scans with complex layouts, damaged text, different formats or other languages may require additional preprocessing, OCR language packs and field rules.

Only synthetic examples are included. Do not commit private invoices, IDs or production records.

MIT license.
