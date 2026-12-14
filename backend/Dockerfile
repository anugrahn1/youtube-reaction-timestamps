FROM node:24-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build -- --mode docker

FROM python:3.14-slim-bookworm
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    REACTION_TIMESTAMPS_DATA=/data \
    REACTION_TIMESTAMPS_NODE=/usr/local/bin/node \
    REACTION_TIMESTAMPS_WEB_ROOT=/app/frontend

RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg libatomic1 libsndfile1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home app \
    && install -d -o app -g app /data

COPY --from=frontend /usr/local/bin/node /usr/local/bin/node
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app
COPY backend/audio-test/audfprint ./audio-test/audfprint
COPY --from=frontend /build/dist ./frontend

USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
