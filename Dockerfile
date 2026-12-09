# Krishi Voice: Python standard library only, so there is nothing to install.
FROM python:3.12-slim
WORKDIR /app
COPY app.py ./
COPY krishi_voice ./krishi_voice
COPY static ./static
COPY data ./data
COPY customers ./customers
ENV HOST=0.0.0.0 PORT=8000 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
EXPOSE 8000
CMD ["python", "app.py"]
