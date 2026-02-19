FROM python:3.11-slim

WORKDIR /app

# deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# app code
COPY . .

# recomandat: nu rula ca root
RUN useradd -m appuser
USER appuser

CMD ["python", "-u", "main.py"]
