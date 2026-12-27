FROM python:3.12-slim

WORKDIR /app

# Install Tesseract OCR with English, Tamil, and Hindi language packs
RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-tam \
    tesseract-ocr-hin \
    fonts-noto-core \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt requirements-optional.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir "motor>=3.6.0,<4.0.0" "pytesseract>=0.3.13,<1.0.0"

COPY app ./app
RUN mkdir -p /app/data/private_uploads

ENV APP_ENV=production
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
