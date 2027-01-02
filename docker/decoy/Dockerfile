FROM python:3.12-alpine
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY honeytrap /app/honeytrap
COPY docker/decoy/server.py /app/server.py
RUN pip install --no-cache-dir pydantic && addgroup -S decoy && adduser -S -G decoy decoy
USER decoy
EXPOSE 8080
HEALTHCHECK --interval=20s --timeout=3s --start-period=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=2)"
CMD ["python", "server.py"]
