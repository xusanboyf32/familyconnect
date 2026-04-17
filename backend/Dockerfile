# backend/Dockerfile

FROM python:3.11-slim

# Ishchi papka
WORKDIR /app

# Tizim paketlari
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Requirements o'rnatish
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Kod ko'chirish
COPY . .

# Port
EXPOSE 8000

# Ishga tushirish
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
