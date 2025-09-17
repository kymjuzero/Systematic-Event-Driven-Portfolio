# syntax=docker/dockerfile:1.4
# Root Dockerfile for building both frontend and backend services

# Frontend build stage
FROM node:18-slim AS frontend-deps
WORKDIR /app/frontend

# Install pnpm
RUN npm install -g pnpm

COPY frontend/package*.json ./
COPY frontend/pnpm-lock.yaml ./
RUN --mount=type=cache,target=/root/.pnpm-store \
    pnpm install --frozen-lockfile --prod

FROM node:18-slim AS frontend-builder
WORKDIR /app/frontend

# Install pnpm
RUN npm install -g pnpm

COPY --from=frontend-deps /app/frontend/node_modules ./node_modules
COPY frontend/ .
RUN pnpm run build

# Backend build stage
FROM python:3.11-slim AS backend-deps
WORKDIR /app/backend
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim AS backend-builder
WORKDIR /app/backend
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*
COPY --from=backend-deps /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=backend-deps /usr/local/bin /usr/local/bin
COPY backend/src/ ./src/
COPY backend/.env.example .env
RUN mkdir -p uploads data

# Final frontend stage
FROM nginx:alpine AS frontend
COPY --from=frontend-builder /app/frontend/dist /usr/share/nginx/html
COPY frontend/nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]

# Final backend stage
FROM python:3.11-slim AS backend
WORKDIR /app
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*
COPY --from=backend-builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=backend-builder /usr/local/bin /usr/local/bin
COPY --from=backend-builder /app/backend/src ./src
COPY --from=backend-builder /app/backend/.env .env
COPY --from=backend-builder /app/backend/uploads ./uploads
COPY --from=backend-builder /app/backend/data ./data
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/api/health || exit 1
CMD ["python", "src/main.py"]
