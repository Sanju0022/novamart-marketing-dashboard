"""
Page 5: Geographic Analysis
Choropleth and bubble maps for state-wise metrics
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys
sys.path.append('..')
from utils.data_loader import load_geographic_data
from utils.charts import format_currency, format_number

st.set_page_config(page_title="Geographic Analysis", page_icon="🗺️", layout="wide")

st.title("🗺️ Geographic Analysis")
st.markdown("State-wise performance metrics and store distribution across India")

# Load data
df = load_geographic_data()

# Quick stats
st.markdown("### Geographic Overview")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("States Covered", len(df))
with col2:
    st.metric("Total Customers", format_number(df['total_customers'].sum()))
with col3:
    st.metric("Total Revenue", format_currency(df['total_revenue'].sum()))
with col4:
    st.metric("Total Stores", f"{df['store_count'].sum():,}")
with col5:
    st.metric("Avg Satisfaction", f"{df['customer_satisfaction'].mean():.2f}/5")

st.markdown("---")

# Section 1: Choropleth Map
st.markdown("## Section 6: State-wise Performance")

col1, col2 = st.columns([4, 1])

with col2:
    map_metric = st.selectbox(
        "Select Metric",
        ['total_revenue', 'total_customers', 'market_penetration', 'yoy_growth', 'customer_satisfaction'],
        format_func=lambda x: x.replace('_', ' ').title(),
        key='choropleth_metric'
    )

with col1:
    # Create scatter_geo map (choropleth approximation for India)
    fig = px.scatter_geo(
        df,
        lat='latitude',
        lon='longitude',
        size=map_metric,
        color=map_metric,
        hover_name='state',
        hover_data={
            'total_revenue': ':,.0f',
            'total_customers': ':,.0f',
            'market_penetration': ':.1f',
            'yoy_growth': ':.1f',
            'customer_satisfaction': ':.2f',
            'latitude': False,
            'longitude': False
        },
        title=f'State-wise {map_metric.replace("_", " ").title()}',
        color_continuous_scale='Blues',
        size_max=50
    )
    
    fig.update_geos(
        visible=True,
        resolution=50,
        showcountries=True,
        countrycolor="gray",
        showsubunits=True,
        subunitcolor="lightgray",
        scope='asia',
        center=dict(lat=20.5937, lon=78.9629),
        projection_scale=4,
        showland=True,
        landcolor='rgb(243, 243, 243)',
        showocean=True,
        oceancolor='rgb(230, 245, 255)'
    )
    
    fig.update_layout(height=550, margin=dict(l=0, r=0, t=40, b=0))
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Maharashtra and Karnataka are top performers; Eastern states show lower penetration but growth potential (YoY growth metric).")

st.markdown("---")

# Section 2: Bubble Map - Store Performance
st.markdown("## Store Performance Map")

col1, col2 = st.columns([4, 1])

with col2:
    st.markdown("**Map Legend:**")
    st.markdown("- **Size:** Store Count")
    st.markdown("- **Color:** Customer Satisfaction")

with col1:
    fig = px.scatter_geo(
        df,
        lat='latitude',
        lon='longitude',
        size='store_count',
        color='customer_satisfaction',
        hover_name='state',
        hover_data={
            'store_count': True,
            'customer_satisfaction': ':.2f',
            'total_customers': ':,.0f',
            'total_revenue': ':,.0f',
            'avg_delivery_days': ':.1f',
            'latitude': False,
            'longitude': False
        },
        title='Store Count (Size) vs Customer Satisfaction (Color)',
        color_continuous_scale='RdYlGn',
        size_max=60
    )
    
    fig.update_geos(
        visible=True,
        resolution=50,
        showcountries=True,
        countrycolor="gray",
        scope='asia',
        center=dict(lat=20.5937, lon=78.9629),
        projection_scale=4,
        showland=True,
        landcolor='rgb(243, 243, 243)'
    )
    
    fig.update_layout(height=550, margin=dict(l=0, r=0, t=40, b=0))
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Large clusters in metro areas; Some high-store-count regions show lower satisfaction (operational issues); Kerala shows small store count but high satisfaction.")

st.markdown("---")

# Regional comparison charts
st.markdown("## Regional Comparison")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Revenue by State")
    df_sorted = df.sort_values('total_revenue', ascending=True)
    
    fig = px.bar(df_sorted, x='total_revenue', y='state', orientation='h',
                 title='Total Revenue by State',
                 color='total_revenue',
                 color_continuous_scale='Blues')
    fig.update_layout(height=500, showlegend=False, xaxis_title='Revenue', yaxis_title='')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### YoY Growth vs Market Penetration")
    
    fig = px.scatter(df, x='market_penetration', y='yoy_growth',
                    size='total_revenue', color='region',
                    hover_name='state',
                    title='Growth Opportunity Matrix',
                    color_discrete_sequence=px.colors.qualitative.Set2)
    
    # Add quadrant lines
    fig.add_hline(y=df['yoy_growth'].median(), line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_vline(x=df['market_penetration'].median(), line_dash="dash", line_color="gray", opacity=0.5)
    
    fig.update_layout(height=500, xaxis_title='Market Penetration (%)', yaxis_title='YoY Growth (%)')
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Detailed state metrics
st.markdown("## State Performance Details")

# Regional filter
selected_region = st.selectbox("Filter by Region", ['All'] + df['region'].unique().tolist())

if selected_region != 'All':
    df_display = df[df['region'] == selected_region].copy()
else:
    df_display = df.copy()

df_display = df_display.sort_values('total_revenue', ascending=False)

# Format for display
df_table = df_display[['state', 'region', 'total_customers', 'total_revenue', 'revenue_per_customer', 
                        'store_count', 'market_penetration', 'yoy_growth', 'customer_satisfaction', 'avg_delivery_days']].copy()

df_table['total_revenue'] = df_table['total_revenue'].apply(lambda x: f"₹{x:,.0f}")
df_table['total_customers'] = df_table['total_customers'].apply(lambda x: f"{x:,}")
df_table['revenue_per_customer'] = df_table['revenue_per_customer'].apply(lambda x: f"₹{x:,.0f}")
df_table['market_penetration'] = df_table['market_penetration'].apply(lambda x: f"{x:.1f}%")
df_table['yoy_growth'] = df_table['yoy_growth'].apply(lambda x: f"{x:+.1f}%")
df_table['customer_satisfaction'] = df_table['customer_satisfaction'].apply(lambda x: f"{x:.2f}")
df_table['avg_delivery_days'] = df_table['avg_delivery_days'].apply(lambda x: f"{x:.1f} days")

df_table.columns = ['State', 'Region', 'Customers', 'Revenue', 'Rev/Customer', 'Stores', 
                    'Penetration', 'YoY Growth', 'Satisfaction', 'Avg Delivery']

st.dataframe(df_table, use_container_width=True, hide_index=True)

# Insights
st.markdown("---")
st.markdown("### Key Insights")

col1, col2, col3 = st.columns(3)

with col1:
    top_state = df.loc[df['total_revenue'].idxmax(), 'state']
    top_revenue = df['total_revenue'].max()
    st.success(f"**Top State:** {top_state} with {format_currency(top_revenue)} revenue")

with col2:
    fastest_growth = df.loc[df['yoy_growth'].idxmax(), 'state']
    growth_rate = df['yoy_growth'].max()
    st.info(f"**Fastest Growing:** {fastest_growth} at {growth_rate:+.1f}% YoY")

with col3:
    best_satisfaction = df.loc[df['customer_satisfaction'].idxmax(), 'state']
    sat_score = df['customer_satisfaction'].max()
    st.warning(f"**Highest Satisfaction:** {best_satisfaction} at {sat_score:.2f}/5")
