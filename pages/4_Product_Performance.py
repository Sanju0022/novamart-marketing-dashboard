"""
Page 4: Product Performance
Treemap, category analysis, and regional product performance
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys
sys.path.append('..')
from utils.data_loader import load_product_sales
from utils.charts import format_currency, format_number

st.set_page_config(page_title="Product Performance", page_icon="📦", layout="wide")

st.title("📦 Product Performance")
st.markdown("Analyze product sales hierarchy, category performance, and regional distribution")

# Load data
df = load_product_sales()

# Sidebar filters
st.sidebar.header("Filters")
selected_categories = st.sidebar.multiselect(
    "Categories",
    options=df['category'].unique().tolist(),
    default=df['category'].unique().tolist()
)

selected_regions = st.sidebar.multiselect(
    "Regions",
    options=df['region'].unique().tolist(),
    default=df['region'].unique().tolist()
)

year_filter = st.sidebar.selectbox("Year", ['All', 2023, 2024], key='prod_year')

# Apply filters
df_filtered = df[
    (df['category'].isin(selected_categories)) &
    (df['region'].isin(selected_regions))
]

if year_filter != 'All':
    df_filtered = df_filtered[df_filtered['year'] == year_filter]

# Quick stats
st.markdown("### Product Overview")
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Sales", format_currency(df_filtered['sales'].sum()))
with col2:
    st.metric("Units Sold", format_number(df_filtered['units_sold'].sum()))
with col3:
    st.metric("Total Profit", format_currency(df_filtered['profit'].sum()))
with col4:
    avg_margin = (df_filtered['profit'].sum() / df_filtered['sales'].sum()) * 100
    st.metric("Avg Profit Margin", f"{avg_margin:.1f}%")
with col5:
    st.metric("Avg Rating", f"{df_filtered['avg_rating'].mean():.2f}/5")

st.markdown("---")

# Section 1: Treemap
st.markdown("## Section 5: Product Sales Hierarchy (Treemap)")

col1, col2 = st.columns([4, 1])

with col2:
    color_metric = st.selectbox("Color by", ['profit_margin', 'avg_rating', 'return_rate'], key='tree_color')
    
with col1:
    # Aggregate data for treemap
    tree_df = df_filtered.groupby(['category', 'subcategory', 'product_name']).agg({
        'sales': 'sum',
        'profit': 'sum',
        'profit_margin': 'mean',
        'avg_rating': 'mean',
        'return_rate': 'mean'
    }).reset_index()
    
    fig = px.treemap(tree_df, 
                     path=[px.Constant("NovaMart"), 'category', 'subcategory', 'product_name'],
                     values='sales',
                     color=color_metric,
                     title=f'Product Hierarchy (Size: Sales, Color: {color_metric.replace("_", " ").title()})',
                     color_continuous_scale='RdYlGn',
                     hover_data=['profit', 'avg_rating'])
    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Electronics dominates sales volume; Fashion has highest margins (color intensity); Identify high-volume low-margin products for pricing review.")

st.markdown("---")

# Section 2: Category Performance
st.markdown("## Category Performance Analysis")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Sales by Category")
    
    category_sales = df_filtered.groupby('category').agg({
        'sales': 'sum',
        'profit': 'sum',
        'units_sold': 'sum'
    }).reset_index()
    
    fig = px.bar(category_sales, x='category', y=['sales', 'profit'],
                 title='Sales vs Profit by Category',
                 barmode='group',
                 color_discrete_sequence=['#1f77b4', '#2ca02c'])
    fig.update_layout(height=400, xaxis_title='Category', yaxis_title='Amount')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### Subcategory Performance")
    
    sub_sales = df_filtered.groupby('subcategory').agg({
        'sales': 'sum',
        'profit_margin': 'mean'
    }).reset_index().sort_values('sales', ascending=True)
    
    fig = px.bar(sub_sales, x='sales', y='subcategory', orientation='h',
                 title='Sales by Subcategory',
                 color='profit_margin',
                 color_continuous_scale='RdYlGn')
    fig.update_layout(height=400, xaxis_title='Sales', yaxis_title='')
    st.plotly_chart(fig, use_container_width=True)

# Regional Product Performance
st.markdown("---")
st.markdown("## Regional Product Performance")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### Sales by Region")
    
    region_cat = df_filtered.groupby(['region', 'category']).agg({'sales': 'sum'}).reset_index()
    
    fig = px.bar(region_cat, x='region', y='sales', color='category',
                 title='Category Sales by Region',
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=400, xaxis_title='Region', yaxis_title='Sales')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### Quarterly Trends")
    
    quarterly = df_filtered.groupby(['quarter', 'category']).agg({'sales': 'sum'}).reset_index()
    
    fig = px.line(quarterly, x='quarter', y='sales', color='category',
                  title='Quarterly Sales Trend by Category',
                  markers=True,
                  color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=400, xaxis_title='Quarter', yaxis_title='Sales')
    st.plotly_chart(fig, use_container_width=True)

st.markdown("---")

# Product Performance Table
st.markdown("### Top Products by Sales")

top_products = df_filtered.groupby(['product_name', 'category', 'subcategory']).agg({
    'sales': 'sum',
    'units_sold': 'sum',
    'profit': 'sum',
    'profit_margin': 'mean',
    'avg_rating': 'mean',
    'return_rate': 'mean'
}).reset_index().sort_values('sales', ascending=False).head(15)

top_products_display = top_products.copy()
top_products_display['sales'] = top_products_display['sales'].apply(lambda x: f"₹{x:,.0f}")
top_products_display['profit'] = top_products_display['profit'].apply(lambda x: f"₹{x:,.0f}")
top_products_display['units_sold'] = top_products_display['units_sold'].apply(lambda x: f"{x:,}")
top_products_display['profit_margin'] = top_products_display['profit_margin'].apply(lambda x: f"{x:.1f}%")
top_products_display['avg_rating'] = top_products_display['avg_rating'].apply(lambda x: f"{x:.1f}")
top_products_display['return_rate'] = top_products_display['return_rate'].apply(lambda x: f"{x:.1f}%")

top_products_display.columns = ['Product', 'Category', 'Subcategory', 'Sales', 'Units Sold', 'Profit', 'Margin', 'Rating', 'Return Rate']

st.dataframe(top_products_display, use_container_width=True, hide_index=True)

# Insights
st.markdown("---")
st.markdown("### Key Insights")

col1, col2, col3 = st.columns(3)

with col1:
    top_cat = df_filtered.groupby('category')['sales'].sum().idxmax()
    top_cat_sales = df_filtered.groupby('category')['sales'].sum().max()
    st.success(f"**Top Category:** {top_cat} with {format_currency(top_cat_sales)} in sales")

with col2:
    best_margin = df_filtered.groupby('category')['profit_margin'].mean().idxmax()
    best_margin_val = df_filtered.groupby('category')['profit_margin'].mean().max()
    st.info(f"**Best Margins:** {best_margin} at {best_margin_val:.1f}% average")

with col3:
    top_rated = df_filtered.groupby('product_name')['avg_rating'].mean().idxmax()
    top_rating = df_filtered.groupby('product_name')['avg_rating'].mean().max()
    st.warning(f"**Top Rated:** {top_rated} at {top_rating:.1f}/5")
