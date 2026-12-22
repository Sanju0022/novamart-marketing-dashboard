"""
NovaMart Marketing Analytics Dashboard
Main application entry point
"""
import streamlit as st

st.set_page_config(
    page_title="NovaMart Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 0;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        margin-top: 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
    }
    .stMetric {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1f77b4;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar navigation
st.sidebar.image("https://img.icons8.com/color/96/combo-chart--v1.png", width=80)
st.sidebar.title("NovaMart Analytics")
st.sidebar.markdown("---")

# Main page content
st.markdown('<p class="main-header">📊 NovaMart Marketing Analytics</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Comprehensive dashboard for marketing performance, customer insights, and ML model evaluation</p>', unsafe_allow_html=True)

st.markdown("---")

# Dashboard overview
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🎯 Dashboard Sections")
    st.markdown("""
    Navigate using the sidebar to explore:
    
    1. **📈 Executive Overview** - Key KPIs, revenue trends, and channel performance
    2. **🎯 Campaign Analytics** - Temporal analysis, comparisons, and calendar heatmaps
    3. **👥 Customer Insights** - Demographics, segmentation, and behavior analysis
    4. **📦 Product Performance** - Sales hierarchy, categories, and regional analysis
    5. **🗺️ Geographic Analysis** - State-wise metrics and store performance maps
    6. **🔄 Attribution & Funnel** - Customer journey, attribution models, and correlations
    7. **🤖 ML Model Evaluation** - Lead scoring model performance and diagnostics
    """)

with col2:
    st.markdown("### 📁 Data Sources")
    st.markdown("""
    This dashboard analyzes 11 interconnected datasets:
    
    | Dataset | Records | Description |
    |---------|---------|-------------|
    | Campaign Performance | 5,858 | Daily marketing metrics |
    | Customer Data | 5,000 | Demographics & behavior |
    | Product Sales | 1,440 | Hierarchical sales data |
    | Lead Scoring | 2,000 | ML model predictions |
    | Geographic Data | 15 | State-level metrics |
    | + 6 more | - | Attribution, funnel, etc. |
    """)

st.markdown("---")

# Quick stats preview
st.markdown("### 🚀 Quick Stats Preview")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Channels", "8", help="Marketing channels analyzed")
with col2:
    st.metric("Regions Covered", "5", help="North, South, East, West, Central")
with col3:
    st.metric("Customer Segments", "5", help="Premium, Regular, Budget, New, Churned")
with col4:
    st.metric("Indian States", "15", help="Geographic coverage")

st.markdown("---")
st.markdown("### 📖 How to Use")
st.info("""
👈 **Use the sidebar** to navigate between dashboard sections.

Each page contains interactive visualizations with filters and controls. Hover over charts for detailed tooltips, and use dropdowns/sliders to customize views.

**Tips:**
- Use date range selectors to focus on specific periods
- Toggle between metrics (Revenue, Conversions, ROAS) for different perspectives
- Click on chart elements to drill down where available
""")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #888;'>"
    "NovaMart Analytics Dashboard | Built with Streamlit & Plotly | "
    "Masters of AI in Business Program"
    "</div>",
    unsafe_allow_html=True
)
