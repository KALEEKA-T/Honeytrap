FROM python:3.12-alpine
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HONEYTRAP_DB=/data/honeytrap.db
WORKDIR /app
COPY pyproject.toml /app/pyproject.toml
COPY honeytrap /app/honeytrap
COPY console /app/console
RUN pip install --no-cache-dir fastapi uvicorn pydantic && addgroup -S honeytrap && adduser -S -G honeytrap honeytrap && mkdir -p /data && chown -R honeytrap:honeytrap /data
USER honeytrap
EXPOSE 8000
CMD ["uvicorn", "honeytrap.api:app", "--host", "0.0.0.0", "--port", "8000"]
