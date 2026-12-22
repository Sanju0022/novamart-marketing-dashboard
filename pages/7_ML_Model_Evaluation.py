"""
Page 7: ML Model Evaluation
Confusion matrix, ROC curve, learning curve, feature importance
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from sklearn.metrics import confusion_matrix, roc_curve, auc, precision_recall_curve, average_precision_score
import sys
sys.path.append('..')
from utils.data_loader import load_lead_scoring, load_feature_importance, load_learning_curve
from utils.charts import format_number

st.set_page_config(page_title="ML Model Evaluation", page_icon="🤖", layout="wide")

st.title("🤖 ML Model Evaluation")
st.markdown("Lead scoring model performance analysis and diagnostics")

# Load data
df_leads = load_lead_scoring()
df_features = load_feature_importance()
df_learning = load_learning_curve()

# Model overview stats
st.markdown("### Model Overview")
col1, col2, col3, col4, col5 = st.columns(5)

y_true = df_leads['actual_converted']
y_pred = df_leads['predicted_class']
y_prob = df_leads['predicted_probability']

accuracy = (y_true == y_pred).mean()
precision = (y_true[y_pred == 1] == 1).mean() if y_pred.sum() > 0 else 0
recall = (y_pred[y_true == 1] == 1).mean() if y_true.sum() > 0 else 0
f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

with col1:
    st.metric("Total Leads", format_number(len(df_leads)))
with col2:
    st.metric("Accuracy", f"{accuracy:.1%}")
with col3:
    st.metric("Precision", f"{precision:.1%}")
with col4:
    st.metric("Recall", f"{recall:.1%}")
with col5:
    st.metric("F1 Score", f"{f1:.2f}")

st.markdown("---")

# Section 1: Confusion Matrix
st.markdown("## Section 7: Confusion Matrix")

col1, col2 = st.columns([2, 1])

with col2:
    threshold = st.slider("Classification Threshold", 0.0, 1.0, 0.5, 0.05, key='cm_threshold')
    display_mode = st.radio("Display Mode", ['Counts', 'Percentages'], key='cm_mode')

with col1:
    # Recalculate predictions based on threshold
    y_pred_thresh = (y_prob >= threshold).astype(int)
    cm = confusion_matrix(y_true, y_pred_thresh)
    
    if display_mode == 'Percentages':
        cm_display = cm / cm.sum() * 100
        text_format = '.1f'
        suffix = '%'
    else:
        cm_display = cm
        text_format = 'd'
        suffix = ''
    
    # Create confusion matrix heatmap
    fig = go.Figure(data=go.Heatmap(
        z=cm_display,
        x=['Predicted: No Convert', 'Predicted: Convert'],
        y=['Actual: No Convert', 'Actual: Convert'],
        text=[[f'{cm_display[i][j]:.1f}{suffix}' if display_mode == 'Percentages' else f'{cm_display[i][j]:,}' 
               for j in range(2)] for i in range(2)],
        texttemplate='%{text}',
        textfont=dict(size=18),
        colorscale='Blues',
        hoverongaps=False
    ))
    
    fig.update_layout(
        title=f'Confusion Matrix (Threshold: {threshold})',
        height=400,
        xaxis_title='Predicted',
        yaxis_title='Actual'
    )
    st.plotly_chart(fig, use_container_width=True)

# Confusion matrix interpretation
st.markdown("#### Interpretation")
tn, fp, fn, tp = cm.ravel()
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.info(f"**True Negatives:** {tn:,}\n\nCorrectly identified non-converters")
with col2:
    st.warning(f"**False Positives:** {fp:,}\n\nNon-converters predicted as converters")
with col3:
    st.error(f"**False Negatives:** {fn:,}\n\nMissed conversions (costly!)")
with col4:
    st.success(f"**True Positives:** {tp:,}\n\nCorrectly identified converters")

st.caption("**Insight:** Model shows good true positive rate; False positives are acceptable (sales team contacts extra leads); False negatives should be minimized (missed opportunities).")

st.markdown("---")

# Section 2: ROC Curve
st.markdown("## Section 7: ROC Curve")

col1, col2 = st.columns([3, 1])

with col1:
    fpr, tpr, thresholds = roc_curve(y_true, y_prob)
    roc_auc = auc(fpr, tpr)
    
    # Find optimal threshold (Youden's J statistic)
    optimal_idx = np.argmax(tpr - fpr)
    optimal_threshold = thresholds[optimal_idx]
    
    fig = go.Figure()
    
    # ROC curve
    fig.add_trace(go.Scatter(
        x=fpr, y=tpr,
        mode='lines',
        name=f'ROC Curve (AUC = {roc_auc:.3f})',
        line=dict(color='#1f77b4', width=2)
    ))
    
    # Random classifier line
    fig.add_trace(go.Scatter(
        x=[0, 1], y=[0, 1],
        mode='lines',
        name='Random Classifier',
        line=dict(dash='dash', color='gray')
    ))
    
    # Optimal point
    fig.add_trace(go.Scatter(
        x=[fpr[optimal_idx]], y=[tpr[optimal_idx]],
        mode='markers',
        name=f'Optimal (thresh={optimal_threshold:.2f})',
        marker=dict(size=15, color='red', symbol='star')
    ))
    
    fig.update_layout(
        title='ROC Curve - Lead Scoring Model',
        xaxis_title='False Positive Rate',
        yaxis_title='True Positive Rate',
        height=450,
        legend=dict(x=0.6, y=0.1)
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### ROC Metrics")
    st.metric("AUC Score", f"{roc_auc:.3f}")
    st.metric("Optimal Threshold", f"{optimal_threshold:.2f}")
    st.metric("TPR at Optimal", f"{tpr[optimal_idx]:.2%}")
    st.metric("FPR at Optimal", f"{fpr[optimal_idx]:.2%}")

st.caption("**Insight:** AUC around 0.75-0.80 indicates good model; Curve stays well above diagonal (random classifier); Optimal threshold around 0.4-0.5.")

st.markdown("---")

# Section 3: Precision-Recall Curve (Bonus)
st.markdown("## Bonus: Precision-Recall Curve")

col1, col2 = st.columns([3, 1])

with col1:
    precision_curve, recall_curve, pr_thresholds = precision_recall_curve(y_true, y_prob)
    avg_precision = average_precision_score(y_true, y_prob)
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=recall_curve, y=precision_curve,
        mode='lines',
        name=f'PR Curve (AP = {avg_precision:.3f})',
        line=dict(color='#2ca02c', width=2)
    ))
    
    # Baseline
    baseline = y_true.mean()
    fig.add_trace(go.Scatter(
        x=[0, 1], y=[baseline, baseline],
        mode='lines',
        name=f'Baseline ({baseline:.2%})',
        line=dict(dash='dash', color='gray')
    ))
    
    fig.update_layout(
        title='Precision-Recall Curve',
        xaxis_title='Recall',
        yaxis_title='Precision',
        height=400
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### PR Metrics")
    st.metric("Avg Precision", f"{avg_precision:.3f}")
    st.metric("Conversion Rate", f"{baseline:.1%}")

st.markdown("---")

# Section 4: Learning Curve
st.markdown("## Section 7: Learning Curve")

col1, col2 = st.columns([4, 1])

with col2:
    show_bands = st.checkbox("Show Confidence Bands", value=True, key='lc_bands')

with col1:
    fig = go.Figure()
    
    if show_bands:
        # Training score confidence band
        fig.add_trace(go.Scatter(
            x=df_learning['training_size'],
            y=df_learning['train_score'] + df_learning['train_score_std'],
            mode='lines', line=dict(width=0), showlegend=False, hoverinfo='skip'
        ))
        fig.add_trace(go.Scatter(
            x=df_learning['training_size'],
            y=df_learning['train_score'] - df_learning['train_score_std'],
            mode='lines', line=dict(width=0), fill='tonexty',
            fillcolor='rgba(31, 119, 180, 0.2)', showlegend=False, hoverinfo='skip'
        ))
        
        # Validation score confidence band
        fig.add_trace(go.Scatter(
            x=df_learning['training_size'],
            y=df_learning['validation_score'] + df_learning['validation_score_std'],
            mode='lines', line=dict(width=0), showlegend=False, hoverinfo='skip'
        ))
        fig.add_trace(go.Scatter(
            x=df_learning['training_size'],
            y=df_learning['validation_score'] - df_learning['validation_score_std'],
            mode='lines', line=dict(width=0), fill='tonexty',
            fillcolor='rgba(255, 127, 14, 0.2)', showlegend=False, hoverinfo='skip'
        ))
    
    # Main curves
    fig.add_trace(go.Scatter(
        x=df_learning['training_size'], y=df_learning['train_score'],
        mode='lines+markers', name='Training Score',
        line=dict(color='#1f77b4', width=2)
    ))
    
    fig.add_trace(go.Scatter(
        x=df_learning['training_size'], y=df_learning['validation_score'],
        mode='lines+markers', name='Validation Score',
        line=dict(color='#ff7f0e', width=2)
    ))
    
    fig.update_layout(
        title='Learning Curve - Training vs Validation Score',
        xaxis_title='Training Set Size',
        yaxis_title='Score',
        height=450,
        legend=dict(x=0.7, y=0.2)
    )
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Curves converging indicates no overfitting; Gap between curves suggests some variance; More data would marginally improve performance.")

st.markdown("---")

# Section 5: Feature Importance
st.markdown("## Section 7: Feature Importance")

col1, col2 = st.columns([4, 1])

with col2:
    sort_order = st.radio("Sort Order", ['Descending', 'Ascending'], key='fi_sort')
    show_error_bars = st.checkbox("Show Error Bars", value=True, key='fi_error')

with col1:
    df_sorted = df_features.sort_values('importance', ascending=(sort_order == 'Ascending'))
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=df_sorted['importance'],
        y=df_sorted['feature'],
        orientation='h',
        marker_color='#1f77b4',
        error_x=dict(
            type='data',
            array=df_sorted['importance_std'],
            visible=show_error_bars
        )
    ))
    
    fig.update_layout(
        title='Feature Importance for Lead Scoring',
        xaxis_title='Importance Score',
        yaxis_title='Feature',
        height=450
    )
    st.plotly_chart(fig, use_container_width=True)

st.caption("**Insight:** Webinar attendance and form submissions are strongest predictors; Business should invest more in webinars for lead quality; Email opens alone have low predictive value.")

# Feature importance table
st.markdown("### Feature Details")
fi_display = df_features.sort_values('importance', ascending=False).copy()
fi_display['importance'] = fi_display['importance'].apply(lambda x: f"{x:.2%}")
fi_display['importance_std'] = fi_display['importance_std'].apply(lambda x: f"+/-{x:.2%}")
fi_display.columns = ['Feature', 'Importance', 'Std Dev']
st.dataframe(fi_display, use_container_width=True, hide_index=True)

st.markdown("---")

# Key insights
st.markdown("### Model Recommendations")

col1, col2, col3 = st.columns(3)

with col1:
    st.success("""
    **Strengths:**
    - Good discrimination (AUC > 0.75)
    - No severe overfitting
    - Balanced precision/recall
    """)

with col2:
    st.warning("""
    **Areas to Monitor:**
    - False negatives (missed conversions)
    - Threshold optimization
    - Feature drift over time
    """)

with col3:
    st.info("""
    **Business Actions:**
    - Increase webinar investment
    - Prioritize form completion
    - Multi-touch attribution
    """)
