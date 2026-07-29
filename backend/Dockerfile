# NOT BUILT OR TESTED in this session — Docker isn't installed in this
# environment. Written against standard practice; verify it builds
# (`docker build .`) before relying on it. See deployment/README.md.

FROM python:3.11-slim

WORKDIR /app

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY simulation/ ./simulation/
COPY backend/app/ ./app/

ENV DATABASE_URL=sqlite:////data/warehouse.db
VOLUME ["/data"]

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
