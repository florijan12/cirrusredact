FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-slv \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir \
    torch \
    gliner2==2.0.0 \
    peft \
    "transformers>=4.57,<5" \
    sentencepiece \
    protobuf \
    presidio-analyzer \
    presidio-anonymizer \
    spacy \
    pymupdf \
    pytesseract \
    pillow \
    fastapi \
    uvicorn \
    python-multipart

COPY app.py .
COPY static ./static


EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
