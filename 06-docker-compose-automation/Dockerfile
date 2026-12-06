# Multi-stage build shared by all five automations.
# Stage 1: install dependencies into a venv. Stage 2: copy only the venv + app code.
FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
RUN useradd --create-home appuser
COPY --from=builder /opt/venv /opt/venv

ARG APP
COPY llm.py /app/llm.py
COPY ${APP}/ /app/

USER appuser
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
