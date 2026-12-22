"""Chart utility functions for NovaMart Dashboard"""
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

# Color palette
COLORS = {
    'primary': '#1f77b4',
    'secondary': '#ff7f0e',
    'success': '#2ca02c',
    'danger': '#d62728',
    'warning': '#ffbb33',
    'info': '#17a2b8',
    'channels': px.colors.qualitative.Set2,
    'regions': px.colors.qualitative.Pastel,
    'sequential': px.colors.sequential.Blues,
    'diverging': px.colors.diverging.RdBu
}

def format_currency(value):
    if value >= 1e7:
        return f"₹{value/1e7:.2f}Cr"
    elif value >= 1e5:
        return f"₹{value/1e5:.2f}L"
    else:
        return f"₹{value:,.0f}"

def format_number(value):
    if value >= 1e6:
        return f"{value/1e6:.2f}M"
    elif value >= 1e3:
        return f"{value/1e3:.1f}K"
    return f"{value:,.0f}"

def create_kpi_card(title, value, delta=None, delta_color="normal"):
    return {"title": title, "value": value, "delta": delta, "delta_color": delta_color}

def horizontal_bar_chart(df, x, y, title, color=None, orientation='h'):
    fig = px.bar(df, x=x, y=y, orientation=orientation, color=color,
                 title=title, color_discrete_sequence=COLORS['channels'])
    fig.update_layout(showlegend=False if color is None else True,
                      height=400, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def grouped_bar_chart(df, x, y, color, title, barmode='group'):
    fig = px.bar(df, x=x, y=y, color=color, barmode=barmode,
                 title=title, color_discrete_sequence=COLORS['channels'])
    fig.update_layout(height=450, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def stacked_bar_chart(df, x, y, color, title, normalized=False):
    fig = px.bar(df, x=x, y=y, color=color,
                 title=title, color_discrete_sequence=COLORS['channels'],
                 barnorm='percent' if normalized else None)
    fig.update_layout(height=450, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def line_chart(df, x, y, color=None, title=""):
    fig = px.line(df, x=x, y=y, color=color, title=title,
                  color_discrete_sequence=COLORS['channels'])
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def area_chart(df, x, y, color=None, title=""):
    fig = px.area(df, x=x, y=y, color=color, title=title,
                  color_discrete_sequence=COLORS['channels'])
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def histogram_chart(df, x, nbins=20, color=None, title=""):
    fig = px.histogram(df, x=x, nbins=nbins, color=color, title=title,
                       color_discrete_sequence=COLORS['channels'], barmode='overlay')
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def box_plot(df, x, y, title="", points=False):
    fig = px.box(df, x=x, y=y, title=title, color=x,
                 color_discrete_sequence=COLORS['channels'],
                 points='all' if points else False)
    fig.update_layout(height=450, margin=dict(l=20, r=20, t=40, b=20), showlegend=False)
    return fig

def violin_plot(df, x, y, color=None, title=""):
    fig = px.violin(df, x=x, y=y, color=color, title=title,
                    color_discrete_sequence=COLORS['channels'], box=True)
    fig.update_layout(height=450, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def scatter_plot(df, x, y, color=None, size=None, title="", trendline=None):
    fig = px.scatter(df, x=x, y=y, color=color, size=size, title=title,
                     color_discrete_sequence=COLORS['channels'], trendline=trendline,
                     hover_data=df.columns.tolist())
    fig.update_layout(height=500, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def bubble_chart(df, x, y, size, color, title=""):
    fig = px.scatter(df, x=x, y=y, size=size, color=color, title=title,
                     color_discrete_sequence=COLORS['channels'],
                     hover_data=df.columns.tolist())
    fig.update_layout(height=500, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def heatmap(df, title="", annotation=True):
    fig = px.imshow(df, title=title, color_continuous_scale='RdBu_r',
                    aspect='auto', text_auto='.2f' if annotation else False)
    fig.update_layout(height=500, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def calendar_heatmap(df, date_col, value_col, title=""):
    df = df.copy()
    df['week'] = df[date_col].dt.isocalendar().week
    df['dayofweek'] = df[date_col].dt.dayofweek
    df['year'] = df[date_col].dt.year
    
    pivot = df.pivot_table(index='dayofweek', columns='week', values=value_col, aggfunc='sum')
    
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    fig = px.imshow(pivot, title=title, color_continuous_scale='Greens',
                    labels=dict(x='Week', y='Day', color=value_col),
                    y=days, aspect='auto')
    fig.update_layout(height=300, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def donut_chart(df, names, values, title="", hole=0.5):
    fig = px.pie(df, names=names, values=values, title=title, hole=hole,
                 color_discrete_sequence=COLORS['channels'])
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def treemap(df, path, values, color, title=""):
    fig = px.treemap(df, path=path, values=values, color=color, title=title,
                     color_continuous_scale='RdYlGn')
    fig.update_layout(height=500, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def sunburst(df, path, values, title=""):
    fig = px.sunburst(df, path=path, values=values, title=title,
                      color_discrete_sequence=COLORS['channels'])
    fig.update_layout(height=500, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def funnel_chart(df, x, y, title=""):
    fig = px.funnel(df, x=x, y=y, title=title, color_discrete_sequence=COLORS['channels'])
    fig.update_layout(height=450, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def choropleth_india(df, locations, color, title="", hover_data=None):
    fig = px.scatter_geo(df, lat='latitude', lon='longitude', color=color,
                         size=color, title=title, hover_name=locations,
                         hover_data=hover_data, color_continuous_scale='Blues')
    fig.update_geos(fitbounds="locations", visible=True,
                    showcountries=True, countrycolor="gray",
                    showsubunits=True, subunitcolor="gray")
    fig.update_layout(height=500, margin=dict(l=0, r=0, t=40, b=0),
                      geo=dict(scope='asia', center=dict(lat=20.5937, lon=78.9629),
                               projection_scale=4))
    return fig

def bubble_map(df, lat, lon, size, color, hover_name, title=""):
    fig = px.scatter_geo(df, lat=lat, lon=lon, size=size, color=color,
                         hover_name=hover_name, title=title,
                         color_continuous_scale='RdYlGn')
    fig.update_geos(fitbounds="locations", visible=True)
    fig.update_layout(height=500, margin=dict(l=0, r=0, t=40, b=0),
                      geo=dict(scope='asia', center=dict(lat=20.5937, lon=78.9629),
                               projection_scale=4))
    return fig

def confusion_matrix_plot(y_true, y_pred, title="Confusion Matrix"):
    from sklearn.metrics import confusion_matrix
    cm = confusion_matrix(y_true, y_pred)
    
    fig = go.Figure(data=go.Heatmap(
        z=cm, x=['Predicted: No', 'Predicted: Yes'],
        y=['Actual: No', 'Actual: Yes'],
        text=cm, texttemplate='%{text}', colorscale='Blues',
        hoverongaps=False
    ))
    fig.update_layout(title=title, height=400, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def roc_curve_plot(y_true, y_prob, title="ROC Curve"):
    from sklearn.metrics import roc_curve, auc
    fpr, tpr, thresholds = roc_curve(y_true, y_prob)
    roc_auc = auc(fpr, tpr)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=fpr, y=tpr, mode='lines', name=f'ROC (AUC={roc_auc:.3f})',
                             line=dict(color=COLORS['primary'], width=2)))
    fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode='lines', name='Random',
                             line=dict(dash='dash', color='gray')))
    
    # Optimal threshold
    optimal_idx = np.argmax(tpr - fpr)
    fig.add_trace(go.Scatter(x=[fpr[optimal_idx]], y=[tpr[optimal_idx]],
                             mode='markers', name=f'Optimal (thresh={thresholds[optimal_idx]:.2f})',
                             marker=dict(size=12, color=COLORS['danger'])))
    
    fig.update_layout(title=title, xaxis_title='False Positive Rate',
                      yaxis_title='True Positive Rate', height=450,
                      margin=dict(l=20, r=20, t=40, b=20))
    return fig, roc_auc

def learning_curve_plot(df, title="Learning Curve"):
    fig = go.Figure()
    
    # Training score with confidence band
    fig.add_trace(go.Scatter(
        x=df['training_size'], y=df['train_score'] + df['train_score_std'],
        mode='lines', line=dict(width=0), showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=df['training_size'], y=df['train_score'] - df['train_score_std'],
        mode='lines', line=dict(width=0), fill='tonexty',
        fillcolor='rgba(31, 119, 180, 0.2)', showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=df['training_size'], y=df['train_score'], mode='lines+markers',
        name='Training Score', line=dict(color=COLORS['primary'])
    ))
    
    # Validation score with confidence band
    fig.add_trace(go.Scatter(
        x=df['training_size'], y=df['validation_score'] + df['validation_score_std'],
        mode='lines', line=dict(width=0), showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=df['training_size'], y=df['validation_score'] - df['validation_score_std'],
        mode='lines', line=dict(width=0), fill='tonexty',
        fillcolor='rgba(255, 127, 14, 0.2)', showlegend=False
    ))
    fig.add_trace(go.Scatter(
        x=df['training_size'], y=df['validation_score'], mode='lines+markers',
        name='Validation Score', line=dict(color=COLORS['secondary'])
    ))
    
    fig.update_layout(title=title, xaxis_title='Training Set Size',
                      yaxis_title='Score', height=450,
                      margin=dict(l=20, r=20, t=40, b=20))
    return fig

def feature_importance_plot(df, title="Feature Importance", show_error=True):
    df_sorted = df.sort_values('importance', ascending=True)
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df_sorted['importance'], y=df_sorted['feature'],
        orientation='h', marker_color=COLORS['primary'],
        error_x=dict(type='data', array=df_sorted['importance_std']) if show_error else None
    ))
    
    fig.update_layout(title=title, xaxis_title='Importance',
                      yaxis_title='Feature', height=450,
                      margin=dict(l=20, r=20, t=40, b=20))
    return fig

def sankey_diagram(df, title="Customer Journey"):
    # Build node list
    all_nodes = []
    for col in ['touchpoint_1', 'touchpoint_2', 'touchpoint_3', 'touchpoint_4']:
        all_nodes.extend(df[col].dropna().unique().tolist())
    nodes = list(set(all_nodes))
    node_dict = {node: i for i, node in enumerate(nodes)}
    
    sources, targets, values = [], [], []
    for _, row in df.iterrows():
        touchpoints = [row['touchpoint_1'], row['touchpoint_2'], row['touchpoint_3'], row['touchpoint_4']]
        touchpoints = [t for t in touchpoints if pd.notna(t)]
        for i in range(len(touchpoints) - 1):
            sources.append(node_dict[touchpoints[i]])
            targets.append(node_dict[touchpoints[i + 1]])
            values.append(row['customer_count'])
    
    fig = go.Figure(data=[go.Sankey(
        node=dict(pad=15, thickness=20, line=dict(color='black', width=0.5),
                  label=nodes, color=COLORS['channels'][:len(nodes)]),
        link=dict(source=sources, target=targets, value=values)
    )])
    
    fig.update_layout(title=title, height=500, margin=dict(l=20, r=20, t=40, b=20))
    return fig
