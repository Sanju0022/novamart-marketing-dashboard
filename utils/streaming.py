"""Database-backed live metrics and explainable fuzzy-alert rules."""
import os
from datetime import datetime, timezone

import pandas as pd
import psycopg
import streamlit as st

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://novamart:novamart_dev@localhost:5432/novamart")


@st.cache_data(ttl=2, show_spinner=False)
def load_live_metrics(limit=60):
    """Return newest generated events; an empty frame means the stream is not running."""
    query = """
        SELECT event_time AS timestamp, channel, region, impressions, clicks, conversions,
               spend::float, revenue::float, active_customers
        FROM live_marketing_events
        ORDER BY event_time DESC
        LIMIT %s
    """
    try:
        with psycopg.connect(DATABASE_URL, connect_timeout=2) as connection:
            with connection.cursor() as cursor:
                cursor.execute(query, (limit,))
                columns = [column.name for column in cursor.description]
                rows = cursor.fetchall()
            return pd.DataFrame(rows, columns=columns).sort_values("timestamp")
    except Exception:
        return pd.DataFrame()


def stream_is_fresh(df, max_age_seconds=20):
    if df.empty or "timestamp" not in df:
        return False
    latest = pd.Timestamp(df["timestamp"].iloc[-1]).to_pydatetime()
    if latest.tzinfo is None:
        latest = latest.replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - latest.astimezone(timezone.utc)).total_seconds() <= max_age_seconds


def _low_membership(value, severe, healthy):
    """1 below severe, 0 at/above healthy, linear in between."""
    if value <= severe:
        return 1.0
    if value >= healthy:
        return 0.0
    return (healthy - value) / (healthy - severe)


def fuzzy_alerts(df):
    """Score business risk with overlapping fuzzy sets, using the recent stream as context."""
    if len(df) < 5:
        return [{"level": "info", "title": "Learning live baseline", "message": "Collecting enough events to evaluate alert confidence.", "score": 0.0}]

    latest = df.iloc[-1]
    history = df.iloc[:-1]
    roas = latest["revenue"] / max(latest["spend"], 1)
    conversion_rate = latest["conversions"] / max(latest["clicks"], 1)
    revenue_floor = history["revenue"].quantile(0.25)
    customer_floor = history["active_customers"].quantile(0.25)
    roas_floor = (history["revenue"] / history["spend"].clip(lower=1)).quantile(0.25)
    cvr_floor = (history["conversions"] / history["clicks"].clip(lower=1)).quantile(0.25)

    rules = [
        ("ROAS deterioration", _low_membership(roas, roas_floor * 0.75, roas_floor), f"ROAS is {roas:.2f}x versus a recent lower-band baseline of {roas_floor:.2f}x."),
        ("Revenue softness", _low_membership(latest["revenue"], revenue_floor * 0.70, revenue_floor), f"Revenue is ₹{latest['revenue']:,.0f}; the recent lower band is ₹{revenue_floor:,.0f}."),
        ("Conversion efficiency", _low_membership(conversion_rate, cvr_floor * 0.70, cvr_floor), f"Conversion rate is {conversion_rate:.2%} versus {cvr_floor:.2%} lower-band baseline."),
        ("Customer engagement", _low_membership(latest["active_customers"], customer_floor * 0.85, customer_floor), f"Active customers are {latest['active_customers']:,.0f}; lower-band baseline is {customer_floor:,.0f}."),
    ]
    alerts = []
    for title, score, message in rules:
        if score >= 0.75:
            alerts.append({"level": "error", "title": title, "message": message, "score": score})
        elif score >= 0.40:
            alerts.append({"level": "warning", "title": title, "message": message, "score": score})
    if not alerts:
        alerts.append({"level": "success", "title": "Performance is healthy", "message": "All fuzzy risk memberships are below the warning threshold.", "score": 0.0})
    return sorted(alerts, key=lambda alert: alert["score"], reverse=True)
