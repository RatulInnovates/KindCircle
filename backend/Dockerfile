# Build from the repository root: the image needs backend/ and db/.
FROM python:3.12-slim
WORKDIR /srv
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ backend/
COPY db/ db/
RUN useradd --system app && mkdir /srv/uploads && chown app /srv/uploads
ENV UPLOAD_DIR=/srv/uploads
USER app
WORKDIR /srv/backend
CMD ["sh", "-c", "alembic -c ../db/alembic.ini upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
