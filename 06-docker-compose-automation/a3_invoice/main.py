import io
import re

from fastapi import FastAPI, File, HTTPException, UploadFile
from pypdf import PdfReader

app = FastAPI(title="A3 PDF Invoice Extractor")


def extract_fields(text: str) -> dict:
    def find(pattern: str):
        m = re.search(pattern, text, re.IGNORECASE)
        return m.group(1).strip() if m else None

    total = find(r"total(?:\s+due)?\s*[:\-]?\s*[\$₹€£]?\s*([\d,]+\.?\d*)")
    return {
        "invoice_number": find(r"invoice\s*(?:no\.?|number|#)?\s*[:\-#]?\s*([A-Z0-9\-]+)"),
        "date": find(r"date\s*[:\-]?\s*([\d]{1,4}[\-/][\d]{1,2}[\-/][\d]{1,4})"),
        "vendor": find(r"(?:from|vendor|billed by)\s*[:\-]?\s*(.+)"),
        "total": float(total.replace(",", "")) if total else None,
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/extract")
async def extract(file: UploadFile = File(...)):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload a .pdf file")
    data = await file.read()
    try:
        reader = PdfReader(io.BytesIO(data))
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Could not read PDF: {exc}")
    return {"filename": file.filename, "pages": len(reader.pages), "fields": extract_fields(text), "text_preview": text[:500]}
