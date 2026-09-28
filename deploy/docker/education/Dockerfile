FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

COPY services/education/pyproject.toml ./services/education/
RUN cd services/education && uv pip install --system -r pyproject.toml

COPY . .
ENV PYTHONPATH=/app

COPY deploy/docker/education/entrypoint.sh /education.entrypoint.sh
RUN chmod +x /education.entrypoint.sh

EXPOSE 8000

ENTRYPOINT ["/education.entrypoint.sh"]
CMD ["uvicorn", "services.education.app.main:app", "--host", "0.0.0.0", "--port", "8000"]
