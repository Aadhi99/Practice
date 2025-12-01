import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

def create_breakout_chart(data, breakout_analysis, title="Breakout Analysis Chart"):
    """Create a specialized chart showing breakout patterns and levels"""
    
    fig = make_subplots(
        rows=4, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=(
            title, 
            'Support/Resistance Levels', 
            'Volume Analysis', 
            'Breakout Probability'
        ),
        row_heights=[0.5, 0.2, 0.2, 0.1]
    )
    
    # Main price chart with breakout levels
    fig.add_trace(
        go.Candlestick(
            x=data.index,
            open=data['Open'],
            high=data['High'],
            low=data['Low'],
            close=data['Close'],
            name="Price",
            increasing_line_color='green',
            decreasing_line_color='red'
        ),
        row=1, col=1
    )
    
    # Add support and resistance levels
    resistance_breakout = breakout_analysis.get('resistance_breakouts', {})
    support_breakdown = breakout_analysis.get('support_breakdowns', {})
    
    if resistance_breakout.get('resistance_20_level'):
        resistance_level = resistance_breakout['resistance_20_level']
        fig.add_hline(
            y=resistance_level,
            line_dash="dash",
            line_color="red",
            annotation_text="Resistance",
            row=1, col=1
        )
    
    if support_breakdown.get('support_20_level'):
        support_level = support_breakdown['support_20_level']
        fig.add_hline(
            y=support_level,
            line_dash="dash",
            line_color="green",
            annotation_text="Support",
            row=1, col=1
        )
    
    # Bollinger Bands if available
    if all(col in data.columns for col in ['BB_Upper', 'BB_Lower']):
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=data['BB_Upper'],
                mode='lines',
                name='BB Upper',
                line=dict(color='gray', width=1, dash='dot'),
                showlegend=False
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=data['BB_Lower'],
                mode='lines',
                name='BB Lower',
                line=dict(color='gray', width=1, dash='dot'),
                fill='tonexty',
                fillcolor='rgba(128,128,128,0.1)',
                showlegend=False
            ),
            row=1, col=1
        )
    
    # Mark breakout points
    current_price = data['Close'].iloc[-1]
    if resistance_breakout.get('detected'):
        fig.add_annotation(
            x=data.index[-1],
            y=current_price,
            text="🚀 Resistance Breakout",
            showarrow=True,
            arrowhead=1,
            arrowcolor="green",
            bgcolor="lightgreen",
            row=1, col=1
        )
    
    if support_breakdown.get('detected'):
        fig.add_annotation(
            x=data.index[-1],
            y=current_price,
            text="📉 Support Breakdown",
            showarrow=True,
            arrowhead=1,
            arrowcolor="red",
            bgcolor="lightcoral",
            row=1, col=1
        )
    
    # Support/Resistance strength chart
    if len(data) >= 50:
        support_strength = []
        resistance_strength = []
        
        for i in range(20, len(data)):
            window_data = data.iloc[i-20:i]
            support_touches = sum(1 for low in window_data['Low'] if abs(low - window_data['Low'].min()) / window_data['Low'].min() < 0.01)
            resistance_touches = sum(1 for high in window_data['High'] if abs(high - window_data['High'].max()) / window_data['High'].max() < 0.01)
            
            support_strength.append(support_touches)
            resistance_strength.append(resistance_touches)
        
        strength_indices = data.index[20:]
        
        fig.add_trace(
            go.Scatter(
                x=strength_indices,
                y=support_strength,
                mode='lines',
                name='Support Strength',
                line=dict(color='green', width=2)
            ),
            row=2, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=strength_indices,
                y=resistance_strength,
                mode='lines',
                name='Resistance Strength',
                line=dict(color='red', width=2)
            ),
            row=2, col=1
        )
    
    # Volume analysis with breakout confirmation
    volume_breakout = breakout_analysis.get('volume_breakouts', {})
    volume_colors = []
    
    for i, (idx, row) in enumerate(data.iterrows()):
        if i == 0:
            volume_colors.append('gray')
            continue
            
        prev_close = data['Close'].iloc[i-1]
        curr_close = row['Close']
        curr_volume = row['Volume']
        avg_volume = data['Volume'].rolling(20).mean().iloc[i] if i >= 20 else data['Volume'].mean()
        
        if curr_volume > avg_volume * 1.5:  # High volume
            if curr_close > prev_close:
                volume_colors.append('darkgreen')  # High volume up
            else:
                volume_colors.append('darkred')    # High volume down
        else:
            if curr_close > prev_close:
                volume_colors.append('lightgreen')
            else:
                volume_colors.append('lightcoral')
    
    fig.add_trace(
        go.Bar(
            x=data.index,
            y=data['Volume'],
            name='Volume',
            marker_color=volume_colors,
            opacity=0.7
        ),
        row=3, col=1
    )
    
    # Add volume average line
    if len(data) >= 20:
        volume_avg = data['Volume'].rolling(20).mean()
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=volume_avg,
                mode='lines',
                name='Volume Avg (20)',
                line=dict(color='orange', width=2, dash='dash')
            ),
            row=3, col=1
        )
    
    # Breakout probability over time
    probability_data = []
    for i in range(20, len(data)):
        window_data = data.iloc[i-20:i+1]
        
        # Simple probability calculation based on price position
        recent_high = window_data['High'].max()
        recent_low = window_data['Low'].min()
        current = window_data['Close'].iloc[-1]
        
        if recent_high > recent_low:
            position = (current - recent_low) / (recent_high - recent_low)
            # Probability increases near extremes
            if position > 0.8:
                prob = min(position * 1.2, 1.0)  # Higher probability near resistance
            elif position < 0.2:
                prob = min((1 - position) * 1.2, 1.0)  # Higher probability near support
            else:
                prob = 0.3  # Base probability in middle range
        else:
            prob = 0.3
        
        probability_data.append(prob * 100)
    
    prob_indices = data.index[20:]
    
    fig.add_trace(
        go.Scatter(
            x=prob_indices,
            y=probability_data,
            mode='lines',
            name='Breakout Probability',
            line=dict(color='purple', width=3),
            fill='tozeroy',
            fillcolor='rgba(128,0,128,0.2)'
        ),
        row=4, col=1
    )
    
    # Add current breakout probability
    current_prob = breakout_analysis.get('breakout_probability', 0) * 100
    fig.add_hline(
        y=current_prob,
        line_dash="solid",
        line_color="purple",
        annotation_text=f"Current: {current_prob:.1f}%",
        row=4, col=1
    )
    
    # Update layout
    fig.update_layout(
        title=title,
        xaxis_rangeslider_visible=False,
        height=1000,
        showlegend=True,
        legend=dict(x=0, y=1, traceorder="normal")
    )
    
    # Update y-axes
    fig.update_yaxes(title_text="Price ($)", row=1, col=1)
    fig.update_yaxes(title_text="Strength", row=2, col=1, range=[0, 10])
    fig.update_yaxes(title_text="Volume", row=3, col=1)
    fig.update_yaxes(title_text="Probability (%)", row=4, col=1, range=[0, 100])
    
    return fig

def create_breakout_summary_chart(breakout_analysis):
    """Create a summary chart of breakout scores"""
    
    breakout_types = {
        'Resistance Breakout': breakout_analysis.get('resistance_breakouts', {}).get('score', 0),
        'Support Breakdown': breakout_analysis.get('support_breakdowns', {}).get('score', 0),
        'Bollinger Breakout': breakout_analysis.get('bollinger_breakouts', {}).get('score', 0),
        'Volume Breakout': breakout_analysis.get('volume_breakouts', {}).get('score', 0),
        'Consolidation Breakout': breakout_analysis.get('consolidation_breakouts', {}).get('score', 0),
        'Pattern Breakout': breakout_analysis.get('pattern_breakouts', {}).get('score', 0),
        'Momentum Breakout': breakout_analysis.get('momentum_breakouts', {}).get('score', 0),
        'Gap Breakout': breakout_analysis.get('gap_breakouts', {}).get('score', 0)
    }
    
    # Filter out zero scores
    filtered_breakouts = {k: v for k, v in breakout_types.items() if v > 0}
    
    if not filtered_breakouts:
        # Create empty chart
        fig = go.Figure()
        fig.add_annotation(
            text="No significant breakouts detected",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=16)
        )
        fig.update_layout(
            title="Breakout Analysis Summary",
            height=400
        )
        return fig
    
    # Create radar chart
    categories = list(filtered_breakouts.keys())
    values = list(filtered_breakouts.values())
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Breakout Scores',
        line_color='rgb(255,140,0)',
        fillcolor='rgba(255,140,0,0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        title="Breakout Analysis Summary - Scores by Type",
        height=500
    )
    
    return fig
