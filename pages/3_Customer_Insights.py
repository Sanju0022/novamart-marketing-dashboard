"""
Page 3: Customer Insights
Distribution charts, relationships, and segmentation analysis
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys
sys.path.append('..')
from utils.data_loader import load_customer_data
from utils.charts import format_currency, format_number

st.set_page_config(page_title="Customer Insights", page_icon="👥", layout="wide")

st.title("👥 Customer Insights")
st.markdown("Deep dive into customer demographics, behavior patterns, and segmentation analysis")

# Load data
df = load_customer_data()

# Sidebar filters
st.sidebar.header("Filters")
selected_segments = st.sidebar.multiselect(
    "Customer Segments",
    options=df['customer_segment'].unique().tolist(),
    default=df['customer_segment'].unique().tolist()
)

selected_regions = st.sidebar.multiselect(
    "Regions",
    options=df['region'].unique().tolist(),
    default=df['region'].unique().tolist()
)

# Apply filters
df_filtered = df[
    (df['customer_segment'].isin(selected_segments)) &
    (df['region'].isin(selected_regions))
]

# Quick stats
st.markdown("### Customer Overview")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Customers", format_number(len(df_filtered)))
with col2:
    st.metric("Avg. Lifetime Value", format_currency(df_filtered['lifetime_value'].mean()))
with col3:
    st.metric("Avg. Satisfaction", f"{df_filtered['satisfaction_score'].mean():.2f}/5")
with col4:
    churn_rate = (df_filtered['is_churned'].sum() / len(df_filtered)) * 100
    st.metric("Churn Rate", f"{churn_rate:.1f}%")
with col5:
    st.metric("Avg. Purchases", f"{df_filtered['total_purchases'].mean():.0f}")

st.markdown("---")

# Section 1: Distribution Charts
st.markdown("## Section 3: Distribution Charts")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 3.1 Customer Age Distribution")
    
    bin_size = st.slider("Bin Width", min_value=2, max_value=15, value=5, key='hist_bins')
    segment_overlay = st.checkbox("Show Segment Overlay", key='hist_overlay')
    
    if segment_overlay:
        fig = px.histogram(df_filtered, x='age', nbins=int((df_filtered['age'].max() - df_filtered['age'].min()) / bin_size),
                          color='customer_segment', title='Age Distribution by Segment',
                          barmode='overlay', opacity=0.7,
                          color_discrete_sequence=px.colors.qualitative.Set2)
    else:
        fig = px.histogram(df_filtered, x='age', nbins=int((df_filtered['age'].max() - df_filtered['age'].min()) / bin_size),
                          title='Customer Age Distribution',
                          color_discrete_sequence=['#1f77b4'])
    
    fig.update_layout(height=400, xaxis_title='Age', yaxis_title='Count')
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("**Insight:** Customer base skews toward 25-40 age range; different segments show distinct age profiles.")

with col2:
    st.markdown("### 3.2 Lifetime Value by Segment")
    
    show_points = st.checkbox("Show Individual Points", key='box_points')
    
    fig = px.box(df_filtered, x='customer_segment', y='lifetime_value',
                 title='LTV Distribution by Customer Segment',
                 color='customer_segment',
                 color_discrete_sequence=px.colors.qualitative.Set2,
                 points='all' if show_points else 'outliers')
    
    fig.update_layout(height=400, xaxis_title='Customer Segment', yaxis_title='Lifetime Value',
                      showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("**Insight:** Premium segment shows highest median and widest spread; Churned segment has low LTV with many outliers (high-value lost customers).")

# Violin Plot
st.markdown("### 3.3 Satisfaction Score by NPS Category")
col1, col2 = st.columns([3, 1])

with col2:
    split_by_channel = st.checkbox("Split by Acquisition Channel", key='violin_split')

with col1:
    if split_by_channel:
        fig = px.violin(df_filtered, x='nps_category', y='satisfaction_score',
                       color='acquisition_channel', title='Satisfaction Distribution by NPS Category & Channel',
                       box=True, color_discrete_sequence=px.colors.qualitative.Set2)
    else:
        fig = px.violin(df_filtered, x='nps_category', y='satisfaction_score',
                       color='nps_category', title='Satisfaction Score Distribution by NPS Category',
                       box=True, color_discrete_sequence=px.colors.qualitative.Set2)
    
    # Order NPS categories logically
    fig.update_xaxes(categoryorder='array', categoryarray=['Detractor', 'Passive', 'Promoter'])
    fig.update_layout(height=450, xaxis_title='NPS Category', yaxis_title='Satisfaction Score')
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Clear separation between groups; Detractors show bimodal distribution suggesting two distinct dissatisfaction drivers.")

st.markdown("---")

# Section 2: Relationship Charts
st.markdown("## Section 4: Relationship Charts")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 4.1 Income vs. Lifetime Value")
    
    show_trendline = st.checkbox("Show Trend Line", value=True, key='scatter_trend')
    
    fig = px.scatter(df_filtered, x='income', y='lifetime_value',
                    color='customer_segment',
                    title='Income vs. Lifetime Value by Segment',
                    color_discrete_sequence=px.colors.qualitative.Set2,
                    hover_data=['customer_id', 'age', 'total_purchases', 'region'],
                    trendline='ols' if show_trendline else None)
    
    fig.update_layout(height=500, xaxis_title='Income', yaxis_title='Lifetime Value')
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("**Insight:** Positive correlation between income and LTV; Premium customers cluster in high-income/high-LTV quadrant; some Budget customers show high LTV (upgrade potential).")

with col2:
    st.markdown("### 4.2 Engagement Metrics Bubble Chart")
    
    # Aggregate by segment
    segment_metrics = df_filtered.groupby('customer_segment').agg({
        'email_open_rate': 'mean',
        'website_visits_monthly': 'mean',
        'app_sessions_monthly': 'mean',
        'lifetime_value': 'sum',
        'customer_id': 'count'
    }).reset_index()
    segment_metrics.columns = ['Segment', 'Email Open Rate', 'Website Visits', 'App Sessions', 'Total LTV', 'Count']
    
    fig = px.scatter(segment_metrics, x='Email Open Rate', y='Website Visits',
                    size='Total LTV', color='Segment',
                    title='Segment Engagement Profile',
                    hover_data=['App Sessions', 'Count'],
                    color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    st.caption("**Insight:** Premium customers have highest engagement; Churned customers show lower engagement metrics.")

st.markdown("---")

# Section 3: Sunburst Segmentation
st.markdown("## Section 5: Customer Segmentation Breakdown")

col1, col2 = st.columns([3, 1])

with col2:
    size_metric = st.selectbox("Size by", ['Customer Count', 'Total LTV'], key='sunburst_size')

with col1:
    if size_metric == 'Customer Count':
        sunburst_df = df_filtered.groupby(['region', 'city_tier', 'customer_segment']).size().reset_index(name='value')
    else:
        sunburst_df = df_filtered.groupby(['region', 'city_tier', 'customer_segment']).agg({'lifetime_value': 'sum'}).reset_index()
        sunburst_df.columns = ['region', 'city_tier', 'customer_segment', 'value']
    
    fig = px.sunburst(sunburst_df, path=['region', 'city_tier', 'customer_segment'], values='value',
                     title=f'Customer Hierarchy: Region > City Tier > Segment ({size_metric})',
                     color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Metro cities (Tier 1) have higher Premium segment concentration; Tier 2/3 cities show growth potential with larger Regular/Budget segments.")

st.markdown("---")

# Customer Segment Summary Table
st.markdown("### Segment Performance Summary")

segment_summary = df_filtered.groupby('customer_segment').agg({
    'customer_id': 'count',
    'lifetime_value': ['mean', 'sum'],
    'total_purchases': 'mean',
    'satisfaction_score': 'mean',
    'is_churned': 'mean',
    'income': 'mean'
}).reset_index()

segment_summary.columns = ['Segment', 'Customers', 'Avg LTV', 'Total LTV', 'Avg Purchases', 'Avg Satisfaction', 'Churn Rate', 'Avg Income']
segment_summary['Churn Rate'] = (segment_summary['Churn Rate'] * 100).round(1).astype(str) + '%'
segment_summary['Avg LTV'] = segment_summary['Avg LTV'].apply(lambda x: f"₹{x:,.0f}")
segment_summary['Total LTV'] = segment_summary['Total LTV'].apply(lambda x: f"₹{x:,.0f}")
segment_summary['Avg Income'] = segment_summary['Avg Income'].apply(lambda x: f"₹{x:,.0f}")
segment_summary['Avg Satisfaction'] = segment_summary['Avg Satisfaction'].round(2)
segment_summary['Avg Purchases'] = segment_summary['Avg Purchases'].round(0).astype(int)

st.dataframe(segment_summary, use_container_width=True, hide_index=True)
