FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ .
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 DM_DATA=/app/data
COPY backend/requirements.txt backend/requirements.txt
RUN python -m pip install --no-cache-dir -r backend/requirements.txt && python -m pip check
COPY backend/ backend/
COPY --from=ui /ui/dist frontend/dist/
RUN useradd -m mentor && mkdir -p /app/data && chown mentor /app/data
USER mentor
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","8000"]
