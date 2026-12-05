FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY packages ./packages
COPY apps/api ./apps/api
COPY migrations ./migrations
COPY alembic.ini ./

RUN pip install --no-cache-dir . && \
    pip install --no-cache-dir alembic

EXPOSE 8000

COPY apps/api/entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

ENTRYPOINT ["entrypoint.sh"]
CMD ["uvicorn", "risetkit_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
