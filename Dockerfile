# ---------------------------------------------------------------------------
# Dockerfile — FastAPI backend
# ---------------------------------------------------------------------------
FROM python:3.11-slim

# System deps for psycopg2, bcrypt, docling
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    libmagic1 \
    poppler-utils \
    tesseract-ocr \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /docassistant

# Install Python dependencies first (better layer caching)
COPY app/backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ app/

# Create upload directory
RUN mkdir -p /tmp/docassistant_uploads

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.backend.main:app", \
     "--host", "0.0.0.0", "--port", "8000"]
