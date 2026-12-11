FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt earthengine-api
COPY belesaala belesaala
COPY scripts scripts
ENV VAR_DIR=/data
VOLUME /data
EXPOSE 8000
CMD ["uvicorn", "belesaala.api:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
