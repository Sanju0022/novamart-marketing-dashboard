"""
Page 2: Campaign Analytics
Temporal charts, comparisons, and calendar heatmaps
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
sys.path.append('..')
from utils.data_loader import load_campaign_performance
from utils.charts import format_currency, format_number

st.set_page_config(page_title="Campaign Analytics", page_icon="🎯", layout="wide")

st.title("🎯 Campaign Analytics")
st.markdown("Detailed analysis of marketing campaigns across channels, regions, and time periods")

# Load data
df = load_campaign_performance()

# Sidebar filters
st.sidebar.header("Filters")
date_range = st.sidebar.date_input(
    "Date Range",
    value=(df['date'].min(), df['date'].max()),
    min_value=df['date'].min(),
    max_value=df['date'].max()
)

selected_channels = st.sidebar.multiselect(
    "Channels",
    options=df['channel'].unique().tolist(),
    default=df['channel'].unique().tolist()
)

selected_regions = st.sidebar.multiselect(
    "Regions",
    options=df['region'].unique().tolist(),
    default=df['region'].unique().tolist()
)

# Apply filters
df_filtered = df[
    (df['date'] >= pd.to_datetime(date_range[0])) &
    (df['date'] <= pd.to_datetime(date_range[1])) &
    (df['channel'].isin(selected_channels)) &
    (df['region'].isin(selected_regions))
]

st.markdown("---")

# Section 1: Bar Charts - Comparison
st.markdown("## Section 1: Comparison Charts")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 1.1 Channel Performance (Horizontal Bar)")
    metric_option = st.selectbox(
        "Select Metric",
        ['Revenue', 'Conversions', 'ROAS'],
        key='bar_metric'
    )
    
    if metric_option == 'ROAS':
        channel_agg = df_filtered.groupby('channel').agg({'revenue': 'sum', 'spend': 'sum'}).reset_index()
        channel_agg['value'] = channel_agg['revenue'] / channel_agg['spend']
    else:
        metric_col = metric_option.lower()
        channel_agg = df_filtered.groupby('channel').agg({metric_col: 'sum'}).reset_index()
        channel_agg['value'] = channel_agg[metric_col]
    
    channel_agg = channel_agg.sort_values('value', ascending=True)
    
    fig = px.bar(channel_agg, x='value', y='channel', orientation='h',
                 title=f'{metric_option} by Marketing Channel',
                 color='value', color_continuous_scale='Blues')
    fig.update_layout(height=400, showlegend=False, yaxis_title='', xaxis_title=metric_option)
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("**Insight:** Google Ads and Email drive the highest revenue, while LinkedIn shows lower volume but higher conversion quality.")

with col2:
    st.markdown("### 1.2 Regional Performance by Quarter")
    year_select = st.selectbox("Select Year", [2023, 2024], key='grouped_year')
    
    df_year = df_filtered[df_filtered['year'] == year_select]
    regional_quarterly = df_year.groupby(['region', 'quarter']).agg({'revenue': 'sum'}).reset_index()
    
    fig = px.bar(regional_quarterly, x='quarter', y='revenue', color='region',
                 title=f'Regional Revenue by Quarter ({year_select})',
                 barmode='group', color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=400, xaxis_title='Quarter', yaxis_title='Revenue')
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("**Insight:** West and South regions consistently outperform; Q4 shows significant festive season boost.")

# Stacked Bar Chart
st.markdown("### 1.3 Campaign Type Contribution (Stacked Bar)")
col1, col2 = st.columns([4, 1])

with col2:
    stack_mode = st.radio("View Mode", ['Absolute', 'Percentage'], key='stack_mode')

with col1:
    df_monthly = df_filtered.copy()
    df_monthly['month_year'] = df_monthly['date'].dt.to_period('M').astype(str)
    monthly_campaign = df_monthly.groupby(['month_year', 'campaign_type']).agg({'spend': 'sum'}).reset_index()
    
    fig = px.bar(monthly_campaign, x='month_year', y='spend', color='campaign_type',
                 title='Monthly Spend by Campaign Type',
                 barnorm='percent' if stack_mode == 'Percentage' else None,
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=400, xaxis_title='Month', 
                      yaxis_title='Spend (%)' if stack_mode == 'Percentage' else 'Spend',
                      xaxis_tickangle=-45)
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Lead Generation campaigns consume the largest budget share; Seasonal Sale campaigns spike during Q4.")

st.markdown("---")

# Section 2: Temporal Charts
st.markdown("## Section 2: Temporal Charts")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 2.1 Revenue Trend Over Time")
    
    agg_options = st.radio("Aggregation Level", ['Daily', 'Weekly', 'Monthly'], horizontal=True, key='line_agg')
    channel_breakdown = st.checkbox("Show Channel Breakdown", key='channel_break')
    
    if agg_options == 'Daily':
        freq = 'D'
    elif agg_options == 'Weekly':
        freq = 'W'
    else:
        freq = 'M'
    
    if channel_breakdown:
        trend_df = df_filtered.groupby([pd.Grouper(key='date', freq=freq), 'channel']).agg({'revenue': 'sum'}).reset_index()
        fig = px.line(trend_df, x='date', y='revenue', color='channel',
                      title=f'{agg_options} Revenue Trend by Channel')
    else:
        trend_df = df_filtered.groupby(pd.Grouper(key='date', freq=freq)).agg({'revenue': 'sum'}).reset_index()
        fig = px.line(trend_df, x='date', y='revenue', title=f'{agg_options} Revenue Trend')
        fig.update_traces(line_color='#1f77b4')
    
    fig.update_layout(height=400, xaxis_title='Date', yaxis_title='Revenue')
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("**Insight:** Clear upward trend with strong seasonality (Diwali/Christmas peaks); weekend patterns visible in daily view.")

with col2:
    st.markdown("### 2.2 Cumulative Conversions (Area Chart)")
    
    region_filter = st.selectbox("Filter by Region", ['All'] + df['region'].unique().tolist(), key='area_region')
    
    if region_filter != 'All':
        df_area = df_filtered[df_filtered['region'] == region_filter]
    else:
        df_area = df_filtered.copy()
    
    cumulative_df = df_area.groupby(['date', 'channel']).agg({'conversions': 'sum'}).reset_index()
    cumulative_df = cumulative_df.sort_values('date')
    cumulative_df['cumulative'] = cumulative_df.groupby('channel')['conversions'].cumsum()
    
    fig = px.area(cumulative_df, x='date', y='cumulative', color='channel',
                  title='Cumulative Conversions by Channel',
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=400, xaxis_title='Date', yaxis_title='Cumulative Conversions')
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("**Insight:** Email and Google Ads form the foundation of cumulative conversions.")

st.markdown("---")

# Section 3: Calendar Heatmap
st.markdown("## Section 3: Calendar Heatmap - Daily Performance")

col1, col2 = st.columns([1, 4])

with col1:
    cal_year = st.selectbox("Year", [2023, 2024], key='cal_year')
    cal_metric = st.selectbox("Metric", ['revenue', 'conversions', 'clicks'], key='cal_metric')

with col2:
    df_cal = df_filtered[df_filtered['year'] == cal_year].copy()
    df_cal['week'] = df_cal['date'].dt.isocalendar().week
    df_cal['dayofweek'] = df_cal['date'].dt.dayofweek
    df_cal['month'] = df_cal['date'].dt.month
    
    # Create pivot table
    cal_pivot = df_cal.pivot_table(index='dayofweek', columns='week', values=cal_metric, aggfunc='sum')
    
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    fig = px.imshow(cal_pivot, 
                    title=f'Daily {cal_metric.title()} Intensity ({cal_year})',
                    labels=dict(x='Week of Year', y='Day of Week', color=cal_metric.title()),
                    y=days,
                    color_continuous_scale='Greens',
                    aspect='auto')
    fig.update_layout(height=300)
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Visual patterns for weekday vs. weekend performance; festive season (Oct-Nov) shows intense activity; summer months show lower intensity.")

st.markdown("---")

# Performance metrics summary
st.markdown("### Period Performance Summary")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Impressions", format_number(df_filtered['impressions'].sum()))
with col2:
    st.metric("Total Clicks", format_number(df_filtered['clicks'].sum()))
with col3:
    st.metric("Total Conversions", format_number(df_filtered['conversions'].sum()))
with col4:
    st.metric("Total Spend", format_currency(df_filtered['spend'].sum()))
with col5:
    st.metric("Total Revenue", format_currency(df_filtered['revenue'].sum()))
