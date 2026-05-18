import plotly.graph_objects as go
from config import CUSTOM_CSS

def update_chart_layout(fig, title=None, height=None):
    
    fig.update_layout(
        paper_bgcolor='#0f0f23',
        plot_bgcolor='#0f0f23',
        font=dict(
            color='white',
            family=CUSTOM_CSS['font-family'],
            size=12
        ),
        margin=dict(l=20, r=20, t=30, b=30),
        title=dict(
            text=title, 
            font=dict(
                color='white',
                family=CUSTOM_CSS['font-family'],
                size=14
            )
        ) if title else None,
        height=height,
        showlegend=True,
        xaxis=dict(
            showgrid=True, 
            gridwidth=1, 
            gridcolor='rgba(15, 15, 35, 0.2)',
            linecolor='rgba(15, 15, 35, 0.5)',
            tickfont=dict(
                family=CUSTOM_CSS['font-family'],
                size=10
            )
        ),
        yaxis=dict(
            showgrid=True, 
            gridwidth=1, 
            gridcolor='rgba(15, 15, 35,0.2)',
            linecolor='rgba(15, 15, 35, 0.5)',
            tickfont=dict(
                family=CUSTOM_CSS['font-family'],
                size=10,
                color='rgba(255, 255, 255, 0.8)'
            ),
            title_font=dict(color='white')
        )
    )
    return fig