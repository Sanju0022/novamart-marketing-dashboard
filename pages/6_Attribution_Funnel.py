"""
Page 6: Attribution & Funnel
Customer journey, attribution models, correlation analysis
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sys
sys.path.append('..')
from utils.data_loader import (load_channel_attribution, load_funnel_data, 
                                load_customer_journey, load_correlation_matrix,
                                load_campaign_performance)
from utils.charts import format_currency, format_number

st.set_page_config(page_title="Attribution & Funnel", page_icon="🔄", layout="wide")

st.title("🔄 Attribution & Funnel Analysis")
st.markdown("Understand customer journey, attribution models, and metric correlations")

# Load data
df_attribution = load_channel_attribution()
df_funnel = load_funnel_data()
df_journey = load_customer_journey()
df_correlation = load_correlation_matrix()
df_campaign = load_campaign_performance()

st.markdown("---")

# Section 1: Funnel Chart
st.markdown("## Section 5: Conversion Funnel")

col1, col2 = st.columns([3, 2])

with col1:
    fig = px.funnel(df_funnel, x='visitors', y='stage',
                   title='Marketing Funnel: Awareness to Purchase',
                   color_discrete_sequence=['#1f77b4'])
    
    fig.update_layout(height=450)
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### Funnel Metrics")
    
    # Calculate stage-to-stage conversion rates
    funnel_metrics = df_funnel.copy()
    funnel_metrics['drop_off'] = funnel_metrics['visitors'].diff(-1).fillna(0)
    funnel_metrics['drop_off_rate'] = (funnel_metrics['drop_off'] / funnel_metrics['visitors'] * 100).round(1)
    
    for _, row in funnel_metrics.iterrows():
        col_a, col_b, col_c = st.columns([2, 1, 1])
        with col_a:
            st.write(f"**{row['stage']}**")
        with col_b:
            st.write(f"{row['visitors']:,}")
        with col_c:
            if row['drop_off'] > 0:
                st.write(f"↓ {row['drop_off_rate']}%")
            else:
                st.write("✓")

st.caption("**Insight:** Biggest drop-off between Awareness and Interest (55% loss); Evaluation to Purchase conversion is healthy (53%); Focus optimization on top-of-funnel.")

st.markdown("---")

# Section 2: Attribution Model Comparison
st.markdown("## Section 5: Attribution Model Comparison")

col1, col2 = st.columns([1, 3])

with col1:
    attribution_model = st.selectbox(
        "Select Attribution Model",
        ['first_touch', 'last_touch', 'linear', 'time_decay', 'position_based'],
        format_func=lambda x: x.replace('_', ' ').title()
    )
    
    st.markdown("---")
    st.markdown("**Model Descriptions:**")
    st.markdown("""
    - **First Touch:** Credit to first interaction
    - **Last Touch:** Credit to last interaction
    - **Linear:** Equal credit across all touchpoints
    - **Time Decay:** More credit to recent touches
    - **Position Based:** 40% first, 40% last, 20% middle
    """)

with col2:
    fig = px.pie(df_attribution, names='channel', values=attribution_model,
                title=f'Channel Attribution ({attribution_model.replace("_", " ").title()} Model)',
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Set2)
    
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(height=450)
    
    # Add center annotation
    total_pct = df_attribution[attribution_model].sum()
    fig.add_annotation(
        text=f"Total<br>100%",
        x=0.5, y=0.5,
        font_size=16,
        showarrow=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Google Ads gets more credit in first-touch; Email gets more credit in last-touch; Linear provides balanced view.")

# Attribution comparison table
st.markdown("### Attribution Model Comparison Table")
st.dataframe(
    df_attribution.style.background_gradient(cmap='Blues', subset=['first_touch', 'last_touch', 'linear', 'time_decay', 'position_based']),
    use_container_width=True,
    hide_index=True
)

st.markdown("---")

# Section 3: Correlation Heatmap
st.markdown("## Section 4: Correlation Matrix")

col1, col2 = st.columns([4, 1])

with col2:
    show_values = st.checkbox("Show Values", value=True, key='corr_values')

with col1:
    fig = px.imshow(df_correlation,
                   title='Marketing Metrics Correlation Matrix',
                   color_continuous_scale='RdBu_r',
                   aspect='auto',
                   text_auto='.2f' if show_values else False,
                   zmin=-1, zmax=1)
    
    fig.update_layout(height=550)
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Strong positive correlation between Spend-Impressions-Clicks; Negative correlation between ROAS and Spend suggests diminishing returns; Cart Abandonment negatively correlates with Conversions.")

st.markdown("---")

# Section 4: Customer Journey Sankey (Bonus)
st.markdown("## Bonus: Customer Journey Sankey Diagram")

# Build Sankey data
all_nodes = []
for col in ['touchpoint_1', 'touchpoint_2', 'touchpoint_3', 'touchpoint_4']:
    all_nodes.extend(df_journey[col].dropna().unique().tolist())
nodes = list(set(all_nodes))
node_dict = {node: i for i, node in enumerate(nodes)}

sources, targets, values = [], [], []
for _, row in df_journey.iterrows():
    touchpoints = [row['touchpoint_1'], row['touchpoint_2'], row['touchpoint_3'], row['touchpoint_4']]
    touchpoints = [t for t in touchpoints if pd.notna(t)]
    for i in range(len(touchpoints) - 1):
        sources.append(node_dict[touchpoints[i]])
        targets.append(node_dict[touchpoints[i + 1]])
        values.append(row['customer_count'])

# Create color palette
colors = px.colors.qualitative.Set2[:len(nodes)]

fig = go.Figure(data=[go.Sankey(
    node=dict(
        pad=15,
        thickness=20,
        line=dict(color='black', width=0.5),
        label=nodes,
        color=colors
    ),
    link=dict(
        source=sources,
        target=targets,
        value=values,
        color='rgba(150,150,150,0.3)'
    )
)])

fig.update_layout(
    title='Customer Journey Flow (Touchpoint Sequences)',
    height=500
)
st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Visualize how customers flow through different touchpoints; Identify common paths to conversion and drop-off points.")

# Journey breakdown
st.markdown("### Customer Journey Breakdown")
df_journey_display = df_journey.copy()
df_journey_display['customer_count'] = df_journey_display['customer_count'].apply(lambda x: f"{x:,}")
df_journey_display.columns = ['Touchpoint 1', 'Touchpoint 2', 'Touchpoint 3', 'Touchpoint 4', 'Customer Count']
st.dataframe(df_journey_display, use_container_width=True, hide_index=True)

st.markdown("---")

# Key correlations insights
st.markdown("### Key Correlation Insights")

col1, col2, col3 = st.columns(3)

with col1:
    st.success("""
    **Strong Positive Correlations:**
    - Ad Spend - Impressions (0.92)
    - Clicks - Conversions (0.82)
    - Impressions - Clicks (0.88)
    """)

with col2:
    st.warning("""
    **Negative Correlations:**
    - ROAS - Ad Spend (-0.25)
    - ROAS - Impressions (-0.30)
    - Cart Abandonment - CTR (-0.22)
    """)

with col3:
    st.info("""
    **Business Implications:**
    - Diminishing returns at high spend
    - Focus on conversion optimization
    - Reduce cart abandonment
    """)
