FROM python:3.12-slim

WORKDIR /app

RUN useradd -m appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY global-bundle.pem .
COPY app/ ./app/

USER appuser
EXPOSE 8000

CMD ["gunicorn", "-w", "2", "--threads", "4", "--timeout", "60", "--max-requests", "1000", "--max-requests-jitter", "100", "-b", "0.0.0.0:8000", "app:create_app()"]
