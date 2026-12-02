FROM node:22-bookworm-slim AS frontend
WORKDIR /app/frontend
COPY server/frontend/package*.json ./
RUN npm ci
COPY server/frontend/ ./
RUN npm run build

FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PRODUCTION=1 PORT=8080
WORKDIR /app
COPY server/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY server/ ./
COPY --from=frontend /app/frontend/build ./frontend/build
RUN python manage.py collectstatic --noinput
EXPOSE 8080
CMD ["sh", "entrypoint.sh"]
