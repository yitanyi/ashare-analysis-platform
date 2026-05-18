import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from utils import update_chart_layout

def create_waterfall_chart(df):
    if len(df) < 41:
        fig = go.Figure()
        fig.add_annotation(text='数据不足，需至少41天数据', x=0.5, y=0.5, showarrow=False)
        return update_chart_layout(fig, '价格冲击分析')
    
    recent_data = df.tail(41)
    if not pd.api.types.is_datetime64_any_dtype(recent_data['date']):
        x_values = [f"Day {i+1}" for i in range(len(recent_data))]
    else:
        x_values = recent_data['date'].dt.strftime('%b-%d').tolist()
    
    fig = go.Figure(go.Waterfall(
        name="价格变化",
        orientation="v",
        measure=["relative"] * (len(recent_data) - 1) + ["total"],
        x=x_values,
        textposition="outside",
        text=recent_data['pct_chg'].round(2).astype(str) + "%",
        y=recent_data['pct_chg'].tolist(),
        connector={"line": {"color": "rgb(63, 63, 63)"}},
        increasing={"marker": {"color": "#8AADB4"}},
        decreasing={"marker": {"color": "#A85353"}}
    ))
    return update_chart_layout(fig, '价格冲击分析')


def create_bubble_chart(df):
    if len(df) < 20:
        fig = go.Figure()
        fig.add_annotation(text='数据不足（需至少20个交易日）', x=0.5, y=0.5, showarrow=False)
        return update_chart_layout(fig, '波动率分析')
    
    df_analysis = df.copy()
    df_analysis['return'] = df_analysis['close'].pct_change()
    df_analysis['volatility'] = df_analysis['return'].rolling(window=5).std()
    df_analysis['volume_size'] = df_analysis['volume'] / df_analysis['volume'].max() * 100
    valid_data = df_analysis.dropna()
    
    if pd.api.types.is_datetime64_any_dtype(valid_data['date']):
        date_text = valid_data['date'].dt.strftime('%Y-%m-%d')
    else:
        date_text = valid_data['date'].astype(str)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=valid_data['volatility'] * 100,
        y=valid_data['return'] * 100,
        mode='markers',
        marker=dict(
            size=valid_data['volume_size'],
            color=valid_data['return'] * 100,
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title="收益率%", y=0.9, yanchor="top")
        ),
        text=date_text,
        hovertemplate='日期: %{text}<br>波动率: %{x:.2f}%<br>收益率: %{y:.2f}%<br>成交量: %{marker.size:.0f}%<extra></extra>'
    ))
    fig.update_layout(xaxis_title='波动率 (%)', yaxis_title='收益率 (%)')
    return update_chart_layout(fig, '波动率分析')


def create_point_figure_chart(df, box_size=1, reversal=3):
    if len(df) < 10:
        fig = go.Figure()
        fig.add_annotation(text='数据不足', x=0.5, y=0.5, showarrow=False)
        return update_chart_layout(fig, '点数图')
    
    prices = df['close'].values
    x_vals, y_vals, symbols = [], [], []
    current_trend = None
    current_column = 0
    
    for i in range(1, min(50, len(prices))):
        price_change = prices[i] - prices[i-1]
        if current_trend is None:
            current_trend = 'X' if price_change > 0 else 'O'
            x_vals.append(current_column)
            y_vals.append(prices[i])
            symbols.append(current_trend)
        else:
            if (current_trend == 'X' and price_change > 0) or (current_trend == 'O' and price_change < 0):
                x_vals.append(current_column)
                y_vals.append(prices[i])
                symbols.append(current_trend)
            else:
                current_column += 1
                current_trend = 'X' if current_trend == 'O' else 'O'
                x_vals.append(current_column)
                y_vals.append(prices[i])
                symbols.append(current_trend)
    
    fig = go.Figure()
    x_points = [x for x, sym in zip(x_vals, symbols) if sym == 'X']
    y_x_points = [y for y, sym in zip(y_vals, symbols) if sym == 'X']
    if x_points:
        fig.add_trace(go.Scatter(
            x=x_points, y=y_x_points, mode='markers',
            marker=dict(symbol='x', size=10, color='#76A06D'),
            name='上涨 (X)'
        ))
    o_points = [x for x, sym in zip(x_vals, symbols) if sym == 'O']
    y_o_points = [y for y, sym in zip(y_vals, symbols) if sym == 'O']
    if o_points:
        fig.add_trace(go.Scatter(
            x=o_points, y=y_o_points, mode='markers',
            marker=dict(symbol='circle', size=10, color='#AD3B32'),
            name='下跌 (O)'
        ))
    return update_chart_layout(fig, '点数图 (Point & Figure)')


def create_heatmap_chart(df):
    if len(df) < 30:
        fig = go.Figure()
        fig.add_annotation(text='数据不足（需至少30个交易日）', x=0.5, y=0.5, showarrow=False)
        return update_chart_layout(fig, '相关性热力图')
    
    periods = [1, 5, 10, 20]
    returns_data = {}
    for period in periods:
        returns_data[f'{period}日收益率'] = df['close'].pct_change(period)
    returns_df = pd.DataFrame(returns_data).dropna()
    correlation_matrix = returns_df.corr()
    
    fig = go.Figure(data=go.Heatmap(
        z=correlation_matrix.values,
        x=correlation_matrix.columns,
        y=correlation_matrix.index,
        colorscale='YlGnBu_r',
        zmin=-1, zmax=1,
        hoverongaps=False,
        colorbar=dict(title="相关系数")
    ))
    return update_chart_layout(fig, '收益率相关性热力图')


def create_var_analysis_chart(df, confidence_level=0.95):
    if len(df) < 50:
        fig = go.Figure()
        fig.add_annotation(text='数据不足（需至少50个交易日）', x=0.5, y=0.5, showarrow=False)
        return update_chart_layout(fig, '在险价值分析')
    
    returns = df['pct_chg'].dropna() / 100
    var_historical = -np.percentile(returns, (1 - confidence_level) * 100)
    
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=returns * 100,
        name='收益率分布',
        nbinsx=30,
        histnorm='probability density',
        marker_color='#ABD7FF',
        opacity=0.7
    ))
    fig.add_vline(
        x=-var_historical * 100,
        line_dash="dash",
        line_color="#A85353",
        annotation_text=f'VaR({confidence_level*100}%) = {-var_historical*100:.2f}%',
        annotation_position="top"
    )
    fig.add_vline(
        x=0,
        line_dash="solid",
        line_color="white",
        annotation_text="零收益线",
        annotation_position="bottom"
    )
    fig.update_layout(xaxis_title='收益率 (%)', yaxis_title='概率密度')
    return update_chart_layout(fig, f'在险价值分析 (置信度 {confidence_level*100}%)')


def create_drawdown_chart(df):
    if len(df) < 20:
        fig = go.Figure()
        fig.add_annotation(text='数据不足', x=0.5, y=0.5, showarrow=False)
        return update_chart_layout(fig, '最大回撤分析')
    
    if 'date' in df.columns and df['date'].dtype == 'object':
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
    
    returns = df['pct_chg'].dropna()
    if len(returns) < 2:
        fig = go.Figure()
        fig.add_annotation(text='有效数据不足', x=0.5, y=0.5, showarrow=False)
        return update_chart_layout(fig, '最大回撤分析')
    
    valid_indices = returns.index
    df_valid = df.loc[valid_indices].copy()
    cumulative_returns = (1 + returns / 100).cumprod()
    running_max = cumulative_returns.expanding().max()
    drawdown = (cumulative_returns - running_max) / running_max * 100
    
    fig = go.Figure()
    if pd.api.types.is_datetime64_any_dtype(df_valid['date']):
        x_data = df_valid['date']
    else:
        x_data = list(range(len(drawdown)))
    
    fig.add_trace(go.Scatter(
        x=x_data, y=drawdown, mode='lines', name='回撤',
        line=dict(color='#A85353', width=2),
        fill='tozeroy', fillcolor='rgba(173, 59, 50, 0.3)'
    ))
    
    if len(drawdown) > 0:
        max_drawdown_idx = drawdown.idxmin()
        max_drawdown = drawdown.min()
        if hasattr(x_data, 'iloc'):
            max_drawdown_date = x_data.loc[max_drawdown_idx]
        else:
            idx_position = drawdown.index.get_loc(max_drawdown_idx) if hasattr(drawdown.index, 'get_loc') else max_drawdown_idx
            max_drawdown_date = x_data[idx_position] if idx_position < len(x_data) else x_data[-1]
        fig.add_trace(go.Scatter(
            x=[max_drawdown_date], y=[max_drawdown], mode='markers+text',
            marker=dict(size=12, color='#FFDD8F'),
            text=[f'最大回撤: {max_drawdown:.2f}%'],
            textposition="top center", name='最大回撤点'
        ))
    
    fig.update_layout(yaxis_title='回撤幅度 (%)', showlegend=True)
    return update_chart_layout(fig, '最大回撤演变图')


def create_advanced_tech_chart(df):
    if len(df) < 30:
        fig = go.Figure()
        fig.add_annotation(text='数据不足（需至少30个交易日）', x=0.5, y=0.5, showarrow=False)
        return update_chart_layout(fig, '高级技术指标')
    
    if 'date' in df.columns and df['date'].dtype == 'object':
        df = df.copy()
        df['date'] = pd.to_datetime(df['date'])
    
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                        subplot_titles=('ADX指标', '动量振荡器'))
    
    if pd.api.types.is_datetime64_any_dtype(df['date']):
        x_data = df['date']
    else:
        x_data = list(range(len(df)))
    

    if len(df) >= 14:
        high_low = df['high'] - df['low']
        high_close = abs(df['high'] - df['close'].shift())
        low_close = abs(df['low'] - df['close'].shift())
        tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = tr.rolling(window=14).mean()
        
        plus_dm = df['high'].diff().apply(lambda x: x if x > 0 else 0)
        minus_dm = (-df['low'].diff()).apply(lambda x: x if x > 0 else 0)
        
        plus_di = 100 * (plus_dm.rolling(window=14).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=14).mean() / atr)
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di)
        adx = dx.rolling(window=14).mean()
        
        fig.add_trace(go.Scatter(x=x_data, y=adx, mode='lines', name='ADX',
                                 line=dict(color='#ABD7FF', width=2)), row=1, col=1)
        fig.add_trace(go.Scatter(x=x_data, y=plus_di, mode='lines', name='+DI',
                                 line=dict(color='#8AADB4', width=2)), row=1, col=1)
        fig.add_trace(go.Scatter(x=x_data, y=minus_di, mode='lines', name='-DI',
                                 line=dict(color='#A85353', width=2)), row=1, col=1)
    

    if len(df) >= 10:
        momentum = df['close'] - df['close'].shift(10)
        fig.add_trace(go.Scatter(x=x_data, y=momentum, mode='lines', name='动量',
                                 line=dict(color='#FFC77D', width=2)), row=2, col=1)
        fig.add_hline(y=0, line_dash="dash", line_color="white", row=2, col=1)
    
    return update_chart_layout(fig, '高级技术指标')