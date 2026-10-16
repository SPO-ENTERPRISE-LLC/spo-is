FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    PYTHONPATH=/app/services/auth

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock* ./
COPY services/auth/pyproject.toml ./services/auth/

RUN uv pip install --system -e ./services/auth

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app_auth", "--app-dir", "services/auth", "--host", "0.0.0.0", "--port", "8000"]
