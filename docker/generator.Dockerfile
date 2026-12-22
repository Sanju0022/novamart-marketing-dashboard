FROM python:3.11-slim

WORKDIR /app
RUN pip install --no-cache-dir "psycopg[binary]>=3.1,<4"
COPY scripts/generate_streaming_data.py scripts/generate_streaming_data.py
COPY data/campaign_performance.csv data/campaign_performance.csv
CMD ["python", "scripts/generate_streaming_data.py"]
