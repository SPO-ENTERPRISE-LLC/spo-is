FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy

WORKDIR /app/services/education

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir uv

COPY services/education/pyproject.toml ./
RUN uv pip install --system -r pyproject.toml

COPY . /app

COPY deploy/docker/education/entrypoint.sh /education.entrypoint.sh
RUN chmod +x /education.entrypoint.sh

RUN sed -i 's/\r$//' /education.entrypoint.sh
RUN sed -i 's/\r$//' /app/services/education/scripts/api_test.sh

EXPOSE 8000

ENTRYPOINT ["/education.entrypoint.sh"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
