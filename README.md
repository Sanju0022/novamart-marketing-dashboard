> MAIB Term-1 Data Visualisation project. NovaMart is a fictional retailer; all campaign, customer and sales data is generated for the exercise.

---

# NovaMart Marketing Analytics Dashboard

A comprehensive Streamlit dashboard for analyzing marketing performance, customer insights, and ML model evaluation for NovaMart - an omnichannel retail company in India.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=Streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

## Live streaming demo (Docker)

The Executive Overview can read an ongoing stream from PostgreSQL. The generator samples and perturbs the existing campaign history every five seconds, providing a realistic local demonstration without changing the original CSV files.

```bash
docker compose -f docker/docker-compose.yml up --build
```

In a second terminal, install the added client dependencies and run the dashboard:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the Executive Overview. Its KPI cards and **Live Event Monitor** refresh every five seconds. PostgreSQL is exposed on `localhost:5432` and persists in the `postgres_data` Docker volume. To stop services, use `docker compose -f docker/docker-compose.yml down`; add `-v` only if you intentionally want to delete the stored stream.

Executive Alerts use explainable fuzzy membership bands derived from the recent stream. ROAS, revenue, conversion rate, and active customers each transition gradually from healthy to warning to critical rather than relying on a single hard cutoff.

## 📊 Dashboard Overview

This dashboard provides **20+ interactive visualizations** across 7 analytical pages:

### Pages

| Page | Description | Key Visualizations |
|------|-------------|-------------------|
| 📈 Executive Overview | KPIs, trends, channel performance | Line charts, Bar charts, Pie charts |
| 🎯 Campaign Analytics | Temporal analysis, comparisons | Grouped bars, Area charts, Calendar heatmap |
| 👥 Customer Insights | Demographics, segmentation | Histogram, Box plot, Violin plot, Scatter, Sunburst |
| 📦 Product Performance | Sales hierarchy, categories | Treemap, Category comparisons |
| 🗺️ Geographic Analysis | State-wise metrics, maps | Choropleth, Bubble map |
| 🔄 Attribution & Funnel | Journey analysis, correlations | Funnel, Donut, Sankey, Heatmap |
| 🤖 ML Model Evaluation | Lead scoring diagnostics | Confusion matrix, ROC, Learning curve, Feature importance |

## 🚀 Quick Start

### Option 1: Streamlit Cloud (Recommended)

1. Fork this repository to your GitHub account
2. Go to [Streamlit Cloud](https://share.streamlit.io/)
3. Click "New app" and connect your GitHub repository
4. Set the main file path to `app.py`
5. Click "Deploy"

### Option 2: Local Development

```bash
# Clone the repository
git clone https://github.com/yourusername/novamart-dashboard.git
cd novamart-dashboard

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the dashboard
streamlit run app.py
```

## 📁 Project Structure

```
novamart-dashboard/
├── app.py                          # Main entry point
├── requirements.txt                # Dependencies
├── README.md                       # Documentation
├── data/                           # CSV data files
│   ├── campaign_performance.csv
│   ├── customer_data.csv
│   ├── product_sales.csv
│   ├── lead_scoring_results.csv
│   ├── feature_importance.csv
│   ├── learning_curve.csv
│   ├── geographic_data.csv
│   ├── channel_attribution.csv
│   ├── funnel_data.csv
│   ├── customer_journey.csv
│   └── correlation_matrix.csv
├── pages/                          # Streamlit pages
│   ├── 1_Executive_Overview.py
│   ├── 2_Campaign_Analytics.py
│   ├── 3_Customer_Insights.py
│   ├── 4_Product_Performance.py
│   ├── 5_Geographic_Analysis.py
│   ├── 6_Attribution_Funnel.py
│   └── 7_ML_Model_Evaluation.py
└── utils/                          # Utility modules
    ├── __init__.py
    ├── data_loader.py              # Data loading with caching
    └── charts.py                   # Chart utilities
```

## 📈 Data Sources

| File | Records | Description |
|------|---------|-------------|
| campaign_performance.csv | 5,858 | Daily marketing campaign metrics |
| customer_data.csv | 5,000 | Customer demographics and behavior |
| product_sales.csv | 1,440 | Hierarchical product sales data |
| lead_scoring_results.csv | 2,000 | ML model predictions |
| geographic_data.csv | 15 | State-level metrics for India |
| channel_attribution.csv | 8 | Attribution model comparisons |
| funnel_data.csv | 6 | Marketing funnel stages |
| customer_journey.csv | 8 | Multi-touchpoint journeys |
| correlation_matrix.csv | 10x10 | Metric correlations |
| feature_importance.csv | 11 | ML feature importance scores |
| learning_curve.csv | 11 | Model learning curve data |

## 🎨 Features

### Interactive Elements
- **Date Range Selectors** - Focus on specific time periods
- **Multi-select Filters** - Filter by channels, regions, segments
- **Metric Toggles** - Switch between Revenue, Conversions, ROAS
- **Aggregation Controls** - Daily/Weekly/Monthly views
- **Threshold Sliders** - Adjust ML classification thresholds

### Visualizations
- Bar Charts (horizontal, grouped, stacked)
- Line and Area Charts
- Histograms, Box Plots, Violin Plots
- Scatter and Bubble Charts
- Heatmaps (correlation, calendar)
- Treemap and Sunburst
- Funnel and Donut Charts
- Geographic Maps
- Sankey Diagrams
- ML Evaluation Charts (ROC, Confusion Matrix, Learning Curve)

## 🔧 Technical Requirements

- Python 3.8+
- Streamlit 1.28+
- Pandas 2.0+
- Plotly 5.18+
- Scikit-learn 1.3+

## 📝 Assignment Context

This dashboard was built as part of the **Masters of AI in Business Program** Data Visualization assignment. It demonstrates:

1. Appropriate chart type selection for different analytical tasks
2. Visual design principles and cognitive load management
3. Interactive dashboard development with Streamlit
4. ML model performance visualization and interpretation
5. Business insight extraction from marketing data

## 💡 Key Business Insights

1. **Channel Performance**: Google Ads and Email drive highest revenue; LinkedIn shows quality over quantity
2. **Seasonality**: Clear Q4 festive season boost; weekend patterns visible in daily data
3. **Customer Segments**: Premium customers cluster in high-income/high-LTV quadrant
4. **Geographic**: Maharashtra and Karnataka are top performers; Eastern states show growth potential
5. **ML Model**: Webinar attendance and form submissions are strongest lead predictors

## 📄 License

This project is for educational purposes as part of the SP Jain School of Global Management curriculum.

---

**Built with ❤️ using Streamlit and Plotly**
