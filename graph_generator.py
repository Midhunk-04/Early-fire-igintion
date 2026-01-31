import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.facecolor'] = 'white'


class GraphGenerator:
    """Generate various graphs and visualizations for the dashboard"""
    
    @staticmethod
    def generate_temporal_lst_graph(dates, temperatures, output_path):
        """
        Graph 1: Temporal Variation of Land Surface Temperature (LST)
        """
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=temperatures,
            mode='lines+markers',
            name='LST',
            line=dict(color='#FF6B6B', width=3),
            marker=dict(size=8, color='#FF6B6B', line=dict(color='white', width=2))
        ))
        
        fig.update_layout(
            title='Future Prediction: Temporal Variation of Land Surface Temperature (LST)',
            xaxis_title='Date',
            yaxis_title='Temperature (°C)',
            template='plotly_white',
            hovermode='x unified',
            font=dict(size=12),
            height=500
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_temperature_trend_graph(dates, temperatures, fire_date=None, output_path=None):
        """
        Graph 2: Multi-Temporal Satellite Image Temperature Trend Analysis
        """
        fig = go.Figure()
        
        # Temperature trend
        fig.add_trace(go.Scatter(
            x=dates,
            y=temperatures,
            mode='lines+markers',
            name='Temperature Trend',
            line=dict(color='#4ECDC4', width=3),
            marker=dict(size=10)
        ))
        
        # Add trend line
        z = np.polyfit(range(len(temperatures)), temperatures, 1)
        p = np.poly1d(z)
        trend_line = p(range(len(temperatures)))
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=trend_line,
            mode='lines',
            name='Trend Line',
            line=dict(color='#FF6B6B', width=2, dash='dash')
        ))
        
        # Mark fire occurrence if provided
        if fire_date:
            fig.add_vline(
                x=fire_date,
                line_dash="dash",
                line_color="red",
                annotation_text="Fire Occurrence",
                annotation_position="top"
            )
        
        fig.update_layout(
            title='Multi-Temporal Satellite Image Temperature Trend Analysis Before Fire Occurrence',
            xaxis_title='Date',
            yaxis_title='Temperature (°C)',
            template='plotly_white',
            hovermode='x unified',
            height=500
        )
        
        if output_path:
            fig.write_html(output_path)
        
        return fig.to_html(full_html=False)
    
    @staticmethod
    def generate_fire_probability_graph(dates, probabilities, output_path):
        """
        Graph 3: Fire Ignition Probability Prediction Using Temporal Diffusion Model
        """
        fig = go.Figure()
        
        # Color gradient based on probability (Ensure floats)
        probs_clean = [float(p.item()) if hasattr(p, 'item') else float(p) for p in probabilities]
        colors = ['green' if p < 0.25 else 'yellow' if p < 0.5 else 'orange' if p < 0.75 else 'red' 
                  for p in probs_clean]
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=probabilities,
            mode='lines+markers',
            name='Fire Probability',
            line=dict(color='#FF6B6B', width=3),
            marker=dict(size=12, color=probabilities, colorscale='YlOrRd', 
                       showscale=True, colorbar=dict(title="Probability"))
        ))
        
        # Add threshold lines
        fig.add_hline(y=0.25, line_dash="dot", line_color="green", 
                     annotation_text="Low Risk Threshold")
        fig.add_hline(y=0.50, line_dash="dot", line_color="yellow", 
                     annotation_text="Moderate Risk Threshold")
        fig.add_hline(y=0.75, line_dash="dot", line_color="orange", 
                     annotation_text="High Risk Threshold")
        
        fig.update_layout(
            title='Future Prediction: Fire Ignition Probability Using Temporal Diffusion Model',
            xaxis_title='Date',
            yaxis_title='Fire Ignition Probability',
            template='plotly_white',
            hovermode='x unified',
            height=500,
            yaxis=dict(range=[0, 1])
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_spatial_heatmap_interactive(risk_matrix, output_path):
        """
        Graph 4: Spatial Heat Map Visualization of Forest Fire Risk Zones
        """
        fig = go.Figure(data=go.Heatmap(
            z=risk_matrix,
            colorscale='YlOrRd',
            zmin=0,
            zmax=1,
            colorbar=dict(title='Fire Risk Probability')
        ))
        
        fig.update_layout(
            title='Spatial Heat Map Visualization of Forest Fire Risk Zones',
            xaxis_title='Longitude Index',
            yaxis_title='Latitude Index',
            template='plotly_white',
            height=600
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_prediction_vs_historical_graph(predicted_dates, predicted_risk, 
                                                historical_dates, historical_events, output_path):
        """
        Graph 5: Comparison of Predicted Fire Risk vs Historical Fire Events
        """
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        # Predicted risk
        fig.add_trace(
            go.Scatter(
                x=predicted_dates,
                y=predicted_risk,
                mode='lines',
                name='Predicted Risk',
                line=dict(color='#4ECDC4', width=3)
            ),
            secondary_y=False
        )
        
        # Historical events
        fig.add_trace(
            go.Scatter(
                x=historical_dates,
                y=historical_events,
                mode='markers',
                name='Historical Fire Events',
                marker=dict(size=15, color='red', symbol='x')
            ),
            secondary_y=True
        )
        
        fig.update_layout(
            title='Comparison of Predicted Fire Risk vs Historical Fire Events',
            template='plotly_white',
            hovermode='x unified',
            height=500
        )
        
        fig.update_xaxes(title_text='Date')
        fig.update_yaxes(title_text='Predicted Risk Probability', secondary_y=False)
        fig.update_yaxes(title_text='Fire Event Occurrence', secondary_y=True)
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_ndvi_trend_graph(dates, ndvi_values, output_path):
        """
        Graph 6: Vegetation Stress (NDVI) Changes Over Time
        """
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=ndvi_values,
            mode='lines+markers',
            name='NDVI',
            line=dict(color='#2ECC71', width=3),
            marker=dict(size=8),
            fill='tozeroy',
            fillcolor='rgba(46, 204, 113, 0.2)'
        ))
        
        # Add healthy vegetation threshold
        fig.add_hline(y=0.6, line_dash="dash", line_color="green", 
                     annotation_text="Healthy Vegetation Threshold")
        
        fig.update_layout(
            title='Future Prediction: Vegetation Stress (NDVI) Changes (Next 30 Days)',
            xaxis_title='Date',
            yaxis_title='NDVI Value',
            template='plotly_white',
            hovermode='x unified',
            height=500,
            yaxis=dict(range=[-1, 1])
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_temperature_gradient_graph(dates, gradients, output_path):
        """
        Graph 7: Temperature Gradient Escalation Analysis
        """
        fig = go.Figure()
        
        # Color based on gradient magnitude
        colors = ['blue' if g < 0 else 'orange' if g < 2 else 'red' for g in gradients]
        
        fig.add_trace(go.Bar(
            x=dates,
            y=gradients,
            name='Temperature Gradient',
            marker=dict(
                color=gradients,
                colorscale='RdYlBu_r',
                showscale=True,
                colorbar=dict(title='Gradient (°C/day)')
            )
        ))
        
        fig.update_layout(
            title='Future Prediction: Temperature Gradient Escalation Analysis',
            xaxis_title='Date',
            yaxis_title='Temperature Gradient (°C/day)',
            template='plotly_white',
            height=500
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_risk_classification_distribution(risk_counts, output_path):
        """
        Graph 8: Fire Risk Classification Distribution
        """
        labels = ['Low Risk', 'Moderate Risk', 'High Risk', 'Critical Risk']
        values = [risk_counts.get('low', 0), risk_counts.get('moderate', 0), 
                 risk_counts.get('high', 0), risk_counts.get('critical', 0)]
        colors = ['#2ECC71', '#F39C12', '#E67E22', '#E74C3C']
        
        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            hole=0.4,
            marker=dict(colors=colors),
            textinfo='label+percent+value',
            textfont=dict(size=14)
        )])
        
        fig.update_layout(
            title='Fire Risk Classification Distribution (Low, Moderate, High, Critical Zones)',
            template='plotly_white',
            height=500
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_model_accuracy_graph(time_horizons, accuracies, output_path):
        """
        Graph 9: Model Prediction Accuracy vs Time Horizon
        """
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=time_horizons,
            y=accuracies,
            mode='lines+markers',
            name='Prediction Accuracy',
            line=dict(color='#9B59B6', width=3),
            marker=dict(size=10)
        ))
        
        fig.add_hline(y=0.85, line_dash="dash", line_color="green", 
                     annotation_text="Target Accuracy (85%)")
        
        fig.update_layout(
            title='Model Prediction Accuracy vs Time Horizon Before Fire Occurrence',
            xaxis_title='Days Before Fire',
            yaxis_title='Prediction Accuracy',
            template='plotly_white',
            hovermode='x unified',
            height=500,
            yaxis=dict(range=[0, 1])
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_alert_trigger_analysis(thresholds, alert_counts, output_path):
        """
        Graph 10: Early Warning Alert Trigger Analysis
        """
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=thresholds,
            y=alert_counts,
            name='Alert Count',
            marker=dict(
                color=alert_counts,
                colorscale='Reds',
                showscale=True,
                colorbar=dict(title='Number of Alerts')
            ),
            text=alert_counts,
            textposition='auto'
        ))
        
        fig.update_layout(
            title='Early Warning Alert Trigger Analysis Based on Fire Probability Thresholds',
            xaxis_title='Fire Probability Threshold',
            yaxis_title='Number of Alerts Triggered',
            template='plotly_white',
            height=500
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_user_activity_graph(dates, activities, output_path):
        """
        Admin Dashboard: User Activity Over Time
        """
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=activities,
            mode='lines+markers',
            name='User Activity',
            line=dict(color='#3498DB', width=3),
            marker=dict(size=8),
            fill='tozeroy',
            fillcolor='rgba(52, 152, 219, 0.2)'
        ))
        
        fig.update_layout(
            title='User Activity Over Time',
            xaxis_title='Date',
            yaxis_title='Number of Predictions',
            template='plotly_white',
            hovermode='x unified',
            height=400
        )
        
        fig.write_html(output_path)
        return output_path
    
    @staticmethod
    def generate_system_performance_graph(metrics, output_path):
        """
        Admin Dashboard: System Performance Metrics
        """
        categories = list(metrics.keys())
        values = list(metrics.values())
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=categories,
            y=values,
            marker=dict(
                color=values,
                colorscale='Viridis',
                showscale=True
            ),
            text=values,
            textposition='auto'
        ))
        
        fig.update_layout(
            title='System Performance Metrics',
            xaxis_title='Metric',
            yaxis_title='Value',
            template='plotly_white',
            height=400
        )
        
        fig.write_html(output_path)
        return output_path


def generate_sample_data_for_graphs():
    """Generate sample data for demonstration purposes"""
    
    # Generate dates (Future 30 days starting today)
    base_date = datetime.now()
    dates = [base_date + timedelta(days=i) for i in range(30)]
    
    # Generate sample temperature data with increasing trend
    temperatures = 25 + np.cumsum(np.random.randn(30) * 0.5 + 0.2)
    
    # Generate sample NDVI data with decreasing trend (vegetation stress)
    ndvi_values = 0.8 - np.cumsum(np.random.randn(30) * 0.01 + 0.005)
    ndvi_values = np.clip(ndvi_values, 0, 1)
    
    # Generate sample fire probabilities
    probabilities = 1 / (1 + np.exp(-(np.arange(30) - 15) / 3))  # Sigmoid curve
    probabilities = np.clip(probabilities + np.random.randn(30) * 0.05, 0, 1)
    
    # Generate temperature gradients
    gradients = np.diff(temperatures, prepend=temperatures[0])
    
    return {
        'dates': dates,
        'temperatures': temperatures,
        'ndvi_values': ndvi_values,
        'probabilities': probabilities,
        'gradients': gradients
    }
