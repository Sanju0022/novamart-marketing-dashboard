"""Continuously generate realistic marketing events from the historical CSV baseline."""
import csv
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parent.parent
HISTORICAL_DATA = ROOT / "data" / "campaign_performance.csv"
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://novamart:novamart_dev@localhost:5432/novamart")
INTERVAL = float(os.getenv("STREAM_INTERVAL_SECONDS", "5"))


def load_baseline():
    with HISTORICAL_DATA.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def positive(value, minimum=0):
    return max(minimum, value)


def create_event(baseline):
    """Sample a historical campaign and perturb it to model a new short time window."""
    row = random.choice(baseline)
    traffic_factor = random.lognormvariate(0, 0.16) * 0.20
    efficiency_factor = random.lognormvariate(0, 0.10)
    impressions = int(float(row["impressions"]) * traffic_factor)
    clicks = int(float(row["clicks"]) * traffic_factor * efficiency_factor)
    conversions = int(float(row["conversions"]) * traffic_factor * efficiency_factor)
    spend = round(float(row["spend"]) * traffic_factor, 2)
    revenue = round(float(row["revenue"]) * traffic_factor * efficiency_factor, 2)
    return (
        datetime.now(timezone.utc), row["channel"], row["region"],
        positive(impressions), positive(clicks), positive(conversions),
        positive(spend), positive(revenue), random.randint(1200, 1800),
    )


def main():
    baseline = load_baseline()
    insert_sql = """
        INSERT INTO live_marketing_events
        (event_time, channel, region, impressions, clicks, conversions, spend, revenue, active_customers)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    while True:
        try:
            with psycopg.connect(DATABASE_URL) as connection:
                while True:
                    with connection.cursor() as cursor:
                        cursor.execute(insert_sql, create_event(baseline))
                    connection.commit()
                    time.sleep(INTERVAL)
        except psycopg.OperationalError as error:
            print(f"Database unavailable ({error}); retrying in 5 seconds", flush=True)
            time.sleep(5)


if __name__ == "__main__":
    main()
