"""Data loading utilities with caching for NovaMart Dashboard"""
import streamlit as st
import pandas as pd
from pathlib import Path

DATA_PATH = Path("data")

@st.cache_data
def load_campaign_performance():
    df = pd.read_csv(DATA_PATH / "campaign_performance.csv")
    df['date'] = pd.to_datetime(df['date'], format='%d/%m/%Y')
    return df

@st.cache_data
def load_customer_data():
    return pd.read_csv(DATA_PATH / "customer_data.csv")

@st.cache_data
def load_product_sales():
    return pd.read_csv(DATA_PATH / "product_sales.csv")

@st.cache_data
def load_lead_scoring():
    return pd.read_csv(DATA_PATH / "lead_scoring_results.csv")

@st.cache_data
def load_feature_importance():
    return pd.read_csv(DATA_PATH / "feature_importance.csv")

@st.cache_data
def load_learning_curve():
    return pd.read_csv(DATA_PATH / "learning_curve.csv")

@st.cache_data
def load_geographic_data():
    return pd.read_csv(DATA_PATH / "geographic_data.csv")

@st.cache_data
def load_channel_attribution():
    return pd.read_csv(DATA_PATH / "channel_attribution.csv")

@st.cache_data
def load_funnel_data():
    return pd.read_csv(DATA_PATH / "funnel_data.csv")

@st.cache_data
def load_customer_journey():
    return pd.read_csv(DATA_PATH / "customer_journey.csv")

@st.cache_data
def load_correlation_matrix():
    return pd.read_csv(DATA_PATH / "correlation_matrix.csv", index_col=0)
