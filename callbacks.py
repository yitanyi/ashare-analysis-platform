from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash_bootstrap_components as dbc
from dash import dcc, html, Input, Output, State, callback_context, dash_table
from scipy.stats import gaussian_kde
from statsmodels.tsa.seasonal import seasonal_decompose
from openai import OpenAI
import dash
from config import CUSTOM_CSS, stocks_data, STOCK_NEWS, DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL
from data_fetcher import fetch_stock_data
from indicators import generate_warning_signals, generate_data_explanation, calculate_rsi, calculate_macd
from charts import (
    create_waterfall_chart, create_bubble_chart, create_point_figure_chart,
    create_heatmap_chart, create_var_analysis_chart, create_drawdown_chart,
    create_advanced_tech_chart
)
from ml_model import train_and_predict, generate_strategy_signals
from utils import update_chart_layout

def register_callbacks(app):



    @app.callback(
        Output("help-modal", "is_open"),
        [Input("open-help", "n_clicks"), Input("close-help", "n_clicks")],
        [State("help-modal", "is_open")],
    )
    def toggle_modal(n1, n2, is_open):
        if n1 or n2:
            return not is_open
        return is_open


    @app.callback(
        Output('main-container', 'style'),
        Input('theme-toggle', 'n_clicks'),
        State('main-container', 'style')
    )
    def toggle_theme(n_clicks, current_style):
        from layouts import BACKGROUND_IMAGE
        if n_clicks and n_clicks % 2 == 1:
            return {
                'background': 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)',
                'backgroundSize': 'cover',
                'padding': '20px',
                'minHeight': '100vh',
                'fontFamily': CUSTOM_CSS['font-family'],
                'backdropFilter': 'blur(10px)'
            }
        else:
            if BACKGROUND_IMAGE:
                return {
                    'backgroundImage': f'url("{BACKGROUND_IMAGE}")',
                    'backgroundSize': 'cover',
                    'backgroundPosition': 'center',
                    'backgroundAttachment': 'fixed',
                    'backgroundRepeat': 'no-repeat',
                    'padding': '20px',
                    'minHeight': '100vh',
                    'fontFamily': CUSTOM_CSS['font-family'],
                    'backdropFilter': 'blur(10px)'
                }
            else:
                return {
                    'background': CUSTOM_CSS['background'],
                    'backgroundSize': 'cover',
                    'padding': '20px',
                    'minHeight': '100vh',
                    'fontFamily': CUSTOM_CSS['font-family'],
                    'backdropFilter': 'blur(10px)'
                }


    @app.callback(
        [Output('stock-data-store', 'data'),
         Output('candlestick-chart', 'figure'),
         Output('returns-distribution', 'figure'),
         Output('technical-indicators', 'figure'),
         Output('volatility-chart', 'figure'),
         Output('seasonal-decomposition', 'figure'),
         Output('current-price', 'children'),
         Output('price-change', 'children'),
         Output('volume', 'children'),
         Output('turnover', 'children'),
         Output('loading-output', 'children'),
         Output('data-table-container', 'children'),
         Output('data-explanation', 'children'),
         Output('warning-signals', 'children')],
        [Input('fetch-button', 'n_clicks')],
        [State('stock-selector', 'value'),
         State('date-picker', 'start_date'),
         State('date-picker', 'end_date'),
         State('tech-indicator-selector', 'value'),
         State('chart-style-selector', 'value')]
    )
    def update_all_charts(n_clicks, stock_code, start_date, end_date, tech_indicators, chart_style):
        if n_clicks is None:
            stock_code = 'sh.000001'
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            end_date = datetime.now().strftime('%Y-%m-%d')
            tech_indicators = ['MA']
            chart_style = 'candle'
        
        df = fetch_stock_data(stock_code, start_date, end_date)
        
        if df is None or df.empty:
            empty_fig = go.Figure()
            empty_fig = update_chart_layout(empty_fig)
            empty_fig.add_annotation(text='未获取到有效数据，请检查参数后重试', x=0.5, y=0.5, showarrow=False)
            empty_table = dash_table.DataTable(
                columns=[{"name": "提示", "id": "message"}],
                data=[{"message": "无数据可用"}],
                style_cell={'textAlign': 'left', 'backgroundColor': CUSTOM_CSS['card-bg'], 'color': 'white'},
                style_header={'backgroundColor': 'rgba(30, 30, 30)', 'fontWeight': 'bold'}
            )
            return [None] + [empty_fig for _ in range(5)] + ["--", "--", "--", "--", "", empty_table,
                                                      "无数据可用，无法生成解读。",
                                                      dbc.Badge("无数据（无法生成预警）", color="secondary")]
        
        latest = df.iloc[-1]
        current_price = f"{latest['close']:.2f}"
        price_change = f"{latest['pct_chg']:.2f}%" if not pd.isna(latest['pct_chg']) else "--"
        volume = f"{latest['volume']/10000:.2f}万手"
        turnover = f"{latest['turn']:.2f}%" if not pd.isna(latest['turn']) else "--"
        
        price_change_style = {"color": CUSTOM_CSS['positive-color']}
        if latest['pct_chg'] < 0:
            price_change_style = {"color": CUSTOM_CSS['negative-color']}
        
    
        table_data = df.tail(30).copy()
        table_data['date'] = table_data['date'].dt.strftime('%Y-%m-%d')
        table_data = table_data[['date', 'open', 'high', 'low', 'close', 'pct_chg', 'volume']]
        table_data.rename(columns={
            'date': '日期', 'open': '开盘', 'high': '最高', 'low': '最低', 
            'close': '收盘', 'pct_chg': '涨跌幅%', 'volume': '成交量'
        }, inplace=True)
        data_table = dash_table.DataTable(
            columns=[{"name": i, "id": i} for i in table_data.columns],
            data=table_data.to_dict('records'),
            style_cell={'textAlign': 'center', 'backgroundColor': CUSTOM_CSS['card-bg'], 'color': 'white'},
            style_header={'backgroundColor': 'rgba(30, 30, 30)', 'fontWeight': 'bold'},
            style_data_conditional=[
         {'if': {'filter_query': '{涨跌幅%} < 0', 'column_id': '涨跌幅%'}, 'color': CUSTOM_CSS['negative-color']},
    {'if': {'filter_query': '{涨跌幅%} > 0', 'column_id': '涨跌幅%'}, 'color': CUSTOM_CSS['positive-color']}
]
        )
        
   
        candlestick_fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                                        subplot_titles=(f'{stocks_data[stock_code]["name"]} K线图', '成交量'),
                                        row_width=[0.2, 0.8])
        if chart_style == 'candle':
            candlestick_fig.add_trace(go.Candlestick(x=df['date'], open=df['open'], high=df['high'],
                                                     low=df['low'], close=df['close'], name='K线',
                                                     increasing_line_color='#9480D3', decreasing_line_color='#E0EEFF', line_width=3), row=1, col=1)
        elif chart_style == 'line':
            candlestick_fig.add_trace(go.Scatter(x=df['date'], y=df['close'], mode='lines', name='收盘价',
                                                 line=dict(color='#B1D2FC', width=4)), row=1, col=1)
        elif chart_style == 'area':
            candlestick_fig.add_trace(go.Scatter(x=df['date'], y=df['close'], mode='lines', fill='tozeroy',
                                                 name='收盘价', line=dict(color='#76A06D', width=4)), row=1, col=1)
        if 'MA' in tech_indicators:
            candlestick_fig.add_trace(go.Scatter(x=df['date'], y=df['ma5'], mode='lines', name='MA5',
                                                 line=dict(color='#D6EAD1', width=3.5)), row=1, col=1)
            candlestick_fig.add_trace(go.Scatter(x=df['date'], y=df['ma20'], mode='lines', name='MA20',
                                                 line=dict(color='#A1BBA1', width=3.5)), row=1, col=1)
            candlestick_fig.add_trace(go.Scatter(x=df['date'], y=df['ma60'], mode='lines', name='MA60',
                                                 line=dict(color='#5565B9', width=3.5)), row=1, col=1)
        if 'BOLL' in tech_indicators:
            candlestick_fig.add_trace(go.Scatter(x=df['date'], y=df['boll_upper'], mode='lines', name='布林上轨',
                                                 line=dict(color='rgba(248, 214, 230, 0.5)', width=3, dash='dash')), row=1, col=1)
            candlestick_fig.add_trace(go.Scatter(x=df['date'], y=df['boll_mid'], mode='lines', name='布林中轨',
                                                 line=dict(color='rgba(0, 242, 254, 0.7)', width=3.5)), row=1, col=1)
            candlestick_fig.add_trace(go.Scatter(x=df['date'], y=df['boll_lower'], mode='lines', name='布林下轨',
                                                 line=dict(color='rgba(248, 214, 230, 0.5)', width=3, dash='dash'),
                                                 fill='tonexty', fillcolor='rgba(248, 214, 230, 0.1)'), row=1, col=1)
        colors = [CUSTOM_CSS['positive-color'] if row['close'] >= row['open'] else CUSTOM_CSS['negative-color'] for _, row in df.iterrows()]
        candlestick_fig.add_trace(go.Bar(x=df['date'], y=df['volume'], name='成交量', marker_color=colors, opacity=0.7), row=2, col=1)
        candlestick_fig = update_chart_layout(candlestick_fig, height=450)
        candlestick_fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        
   
        returns = df['pct_chg'].dropna()
        dist_fig = go.Figure()
        if len(returns) > 1:
            density = gaussian_kde(returns)
            x = np.linspace(returns.min(), returns.max(), 200)
            y = density(x)
            dist_fig.add_trace(go.Histogram(x=returns, name='涨跌幅分布', nbinsx=30, histnorm='probability density',
                                            marker_color='#BEE0F1', opacity=0.7))
            dist_fig.add_trace(go.Scatter(x=x, y=y, mode='lines', name='密度曲线', line=dict(color='white', width=2)))
            dist_fig = update_chart_layout(dist_fig, '涨跌幅分布', height=450)
        else:
            dist_fig = update_chart_layout(dist_fig, '涨跌幅分布', height=450)
            dist_fig.add_annotation(text='数据不足（需至少2个交易日）', x=0.5, y=0.5, showarrow=False)
        
     
        if 'RSI' in tech_indicators and 'MACD' in tech_indicators:
            tech_fig = make_subplots(specs=[[{"secondary_y": True}]], subplot_titles=(''))
            if len(df) > 14:
                rsi_values = calculate_rsi(df['close'].values, 14)
                tech_fig.add_trace(go.Scatter(x=df['date'], y=rsi_values, mode='lines', name='RSI(14)',
                                              line=dict(color='#FFC77D', width=2)), secondary_y=False)
                tech_fig.add_hline(y=70, line_dash="dash", line_color='#A85353')
                tech_fig.add_hline(y=30, line_dash="dash", line_color='#8AADB4')
            if len(df) > 26:
                macd, signal, _ = calculate_macd(df['close'])
                tech_fig.add_trace(go.Scatter(x=df['date'], y=macd, mode='lines', name='MACD',
                                              line=dict(color='#ABD7FF', width=2)), secondary_y=True)
                tech_fig.add_trace(go.Scatter(x=df['date'], y=signal, mode='lines', name='信号线',
                                              line=dict(color='#FFC77D', width=2, dash='dash')), secondary_y=True)
            tech_fig.update_yaxes(title_text="RSI", secondary_y=False, range=[0, 100])
            tech_fig.update_yaxes(title_text="MACD", secondary_y=True)
        elif 'RSI' in tech_indicators:
            tech_fig = make_subplots(rows=1, cols=1, subplot_titles=('RSI指标'))
            if len(df) > 14:
                rsi_values = calculate_rsi(df['close'].values, 14)
                tech_fig.add_trace(go.Scatter(x=df['date'], y=rsi_values, mode='lines', name='RSI(14)',
                                              line=dict(color='#FFC77D', width=2)))
                tech_fig.add_hline(y=70, line_dash="dash", line_color=CUSTOM_CSS['negative-color'])
                tech_fig.add_hline(y=30, line_dash="dash", line_color=CUSTOM_CSS['positive-color'])
                tech_fig.update_yaxes(title_text="RSI", range=[0, 100])
        elif 'MACD' in tech_indicators:
            tech_fig = make_subplots(rows=1, cols=1, subplot_titles=('MACD指标'))
            if len(df) > 26:
                macd, signal, _ = calculate_macd(df['close'])
                tech_fig.add_trace(go.Scatter(x=df['date'], y=macd, mode='lines', name='MACD',
                                              line=dict(color='#ABD7FF', width=2)))
                tech_fig.add_trace(go.Scatter(x=df['date'], y=signal, mode='lines', name='信号线',
                                              line=dict(color='#FFC77D', width=2, dash='dash')))
                tech_fig.update_yaxes(title_text="MACD")
        else:
            tech_fig = make_subplots(rows=1, cols=1, subplot_titles=(' '))
            tech_fig.add_annotation(text='请选择技术指标（RSI或MACD）', x=0.5, y=0.5, showarrow=False)
        tech_fig = update_chart_layout(tech_fig, height=350)
        tech_fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        
     
        volatility_fig = go.Figure()
        volatility_fig.add_trace(go.Scatter(x=df['date'], y=df['volatility'], mode='lines', name='波动率',
                                            line=dict(color='#ABD7FF', width=2)))
        if len(df) > 20:
            df['vol_ma20'] = df['volatility'].rolling(window=20).mean()
            volatility_fig.add_trace(go.Scatter(x=df['date'], y=df['vol_ma20'], mode='lines', name='20日平均波动率',
                                                line=dict(color='#FFC77D', width=2)))
        volatility_fig = update_chart_layout(volatility_fig, '波动率分析', height=350)
        
   
        seasonal_fig = go.Figure()
        if len(df) > 100:
            try:
                result = seasonal_decompose(df['close'].dropna(), model='additive', period=30)
                seasonal_fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                                             subplot_titles=('原始数据', '趋势成分', '季节性成分', '残差'))
                seasonal_fig.add_trace(go.Scatter(x=df['date'], y=result.observed, mode='lines', name='观测值',
                                                  line=dict(color='#fae8ff', width=3)), row=1, col=1)
                seasonal_fig.add_trace(go.Scatter(x=df['date'], y=result.trend, mode='lines', name='趋势',
                                                  line=dict(color='#ceead2', width=3)), row=2, col=1)
                seasonal_fig.add_trace(go.Scatter(x=df['date'], y=result.seasonal, mode='lines', name='季节性',
                                                  line=dict(color='#5bace6', width=3)), row=3, col=1)
                seasonal_fig.add_trace(go.Scatter(x=df['date'], y=result.resid, mode='lines', name='残差',
                                                  line=dict(color='#7992aa', width=3)), row=4, col=1)
                seasonal_fig = update_chart_layout(seasonal_fig, height=400)
            except Exception as e:
                print(f"季节性分解错误: {e}")
                seasonal_fig = update_chart_layout(seasonal_fig, height=400)
                seasonal_fig.add_annotation(text='分解失败，请尝试更长时间范围', x=0.5, y=0.5, showarrow=False)
        else:
            seasonal_fig = update_chart_layout(seasonal_fig, height=400)
            seasonal_fig.add_annotation(text='数据不足（需至少100个交易日）', x=0.5, y=0.5, showarrow=False)
        
        data_explanation = generate_data_explanation(df, stock_code)
        warning_signals = generate_warning_signals(df, tech_indicators)
        warning_components = []
        for signal in warning_signals:
            strength_style = {"high": {'fontSize': '1rem', 'fontWeight': 'bold', 'padding': '10px 15px'},
                              "medium": {'fontSize': '0.9rem', 'padding': '8px 12px'},
                              "low": {'fontSize': '0.85rem', 'padding': '6px 10px'}}
            style = strength_style.get(signal.get("strength", "low"), {'padding': '8px 12px', 'fontSize': '0.9rem'})
            signal_type_icons = {"trend": "📈", "rsi": "🔔", "macd": "⚡", "boll": "📊", "volume": "💧",
                                 "divergence": "🔄", "support_resistance": "⚖️", "volatility": "🌊"}
            icon = signal_type_icons.get(signal["type"], "📋")
            display_text = f"{icon} {signal['text']}"
            warning_components.append(dbc.Badge(display_text, color=signal["color"], pill=True, style=style, className="mb-1"))
        if warning_signals and len(warning_signals) > 0:
            warning_components.insert(0, html.Div([html.Small("信号强度: ", style={'color': 'lightgray'}),
                                                   dbc.Badge("高", color="danger", className="me-1"),
                                                   dbc.Badge("中", color="warning", className="me-1"),
                                                   dbc.Badge("低", color="info")], style={'marginBottom': '10px'}))
        
        return [df.to_dict('records'), candlestick_fig, dist_fig, tech_fig, volatility_fig, seasonal_fig,
                current_price, html.Span(price_change, style=price_change_style), volume, turnover, "", data_table,
                data_explanation, warning_components]


    @app.callback(
        [Output('comparison-data-store', 'data'), Output('comparison-chart', 'figure')],
        [Input('fetch-button', 'n_clicks')],
        [State('compare-selector', 'value'), State('date-picker', 'start_date'), State('date-picker', 'end_date')]
    )
    def update_comparison_chart(n_clicks, compare_codes, start_date, end_date):
        custom_colors = ['#C7C3FF', '#FFEDE9', '#EBBBD8', '#E8E7FF', '#ABD7FF', '#ECFFFE', '#BEE0F1', '#7DA8C9', '#BABECB', '#F2E9FF']
        if n_clicks is None or not compare_codes:
            return [], go.Figure()
        comparison_data = {}
        comparison_fig = go.Figure()
        for i, code in enumerate(compare_codes):
            df = fetch_stock_data(code, start_date, end_date)
            if df is not None and not df.empty:
                comparison_data[code] = df.to_dict('records')
                base_price = df.iloc[0]['close']
                normalized_close = (df['close'] / base_price) * 100
                comparison_fig.add_trace(go.Scatter(x=df['date'], y=normalized_close, mode='lines',
                                                    name=stocks_data[code]['name'],
                                                    line=dict(width=3, color=custom_colors[i % len(custom_colors)])))
        comparison_fig = update_chart_layout(comparison_fig, '股票对比 (价格标准化)', height=400)
        comparison_fig.update_layout(legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        return comparison_data, comparison_fig


    @app.callback(
        Output("download-dataframe-csv", "data"),
        Input("export-data", "n_clicks"),
        [State('stock-data-store', 'data'), State('stock-selector', 'value')],
        prevent_initial_call=True
    )
    def export_data(n_clicks, data, stock_code):
        if n_clicks is None or data is None:
            return dash.no_update
        df = pd.DataFrame(data)
        csv_string = df.to_csv(index=False, encoding='utf-8-sig')
        stock_name = stocks_data[stock_code]['name'] if stock_code in stocks_data else "股票"
        filename = f"{stock_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        return dict(content=csv_string, filename=filename)


    @app.callback(
        [Output("news-title", "children"), Output("news-title", "href"), Output("news-source", "children"), Output("news-index-store", "data")],
        [Input("news-interval", "n_intervals")],
        [State("news-index-store", "data")]
    )
    def update_news(n_intervals, current_index):
        if not STOCK_NEWS:
            return "暂无新闻数据", "#", "无来源", 0
        total_news = len(STOCK_NEWS)
        next_index = (current_index + 1) % total_news
        current_news = STOCK_NEWS[current_index]
        return current_news["title"], current_news["url"], f"来源：{current_news['source']}", next_index


    @app.callback(
        [Output('page1-content', 'style'), Output('page2-content', 'style'), Output('page-toggle', 'children'), Output('page-toggle', 'color')],
        [Input('page-toggle', 'n_clicks')],
        [State('current-page-store', 'data')]
    )
    def toggle_page(n_clicks, current_page):
        if n_clicks is None:
            return {'display': 'block'}, {'display': 'none'}, html.Span("▶ 详细图表", style={'fontWeight': 'bold'}), "warning"
        if current_page == 'page1':
            return {'display': 'none'}, {'display': 'block'}, html.Span("◀ 返回概览", style={'fontWeight': 'bold'}), "success"
        else:
            return {'display': 'block'}, {'display': 'none'}, html.Span("▶ 详细图表", style={'fontWeight': 'bold'}), "warning"

    @app.callback(
        Output('current-page-store', 'data'),
        [Input('page-toggle', 'n_clicks')],
        [State('current-page-store', 'data')]
    )
    def update_page_store(n_clicks, current_page):
        if n_clicks is None:
            return 'page1'
        return 'page2' if current_page == 'page1' else 'page1'


    @app.callback(
        [Output("chart-row1", "style"), Output("chart-row2", "style"), Output("chart-row3", "style"),
         Output("chart-row4", "style"), Output("chart-row5", "style"), Output("chart-row6", "style"),
         Output("chart-row7", "style"), Output("chart-row8", "style"), Output("chart-row9", "style"),
         Output("active-chart-row", "data")],
        [Input("sidebar-btn-row1", "n_clicks"), Input("sidebar-btn-row2", "n_clicks"),
         Input("sidebar-btn-row3", "n_clicks"), Input("sidebar-btn-row4", "n_clicks"),
         Input("sidebar-btn-row5", "n_clicks"), Input("sidebar-btn-row6", "n_clicks"),
         Input("sidebar-btn-row7", "n_clicks"), Input("sidebar-btn-row8", "n_clicks"),
         Input("sidebar-btn-row9", "n_clicks")],
        [State("active-chart-row", "data")]
    )
    def toggle_chart_rows(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8, btn9, active):
        row_styles = [{'display': 'none'} for _ in range(9)]
        ctx = callback_context
        if not ctx.triggered:
            row_styles[0] = {'display': 'flex', 'marginBottom': '20px', 'width': '100%'}
            return tuple(row_styles + ["row1"])
        else:
            trigger_id = ctx.triggered[0]["prop_id"].split(".")[0]
            button_to_row = {"sidebar-btn-row1":0, "sidebar-btn-row2":1, "sidebar-btn-row3":2, "sidebar-btn-row4":3,
                             "sidebar-btn-row5":4, "sidebar-btn-row6":5, "sidebar-btn-row7":6, "sidebar-btn-row8":7,
                             "sidebar-btn-row9":8}
            if trigger_id in button_to_row:
                row_index = button_to_row[trigger_id]
                row_styles[row_index] = {'display': 'flex', 'marginBottom': '20px', 'width': '100%'}
                return tuple(row_styles + [f"row{row_index+1}"])
        row_styles[0] = {'display': 'flex', 'marginBottom': '20px', 'width': '100%'}
        return tuple(row_styles + ["row1"])


    @app.callback(
        [Output('waterfall-chart', 'figure'), Output('bubble-chart', 'figure'), Output('point-figure-chart', 'figure'),
         Output('heatmap-chart', 'figure'), Output('var-analysis-chart', 'figure'), Output('drawdown-chart', 'figure'),
         Output('advanced-tech-chart', 'figure')],
        [Input('stock-data-store', 'data')]
    )
    def update_advanced_charts(stock_data):
        if stock_data is None:
            empty_fig = go.Figure()
            empty_fig.add_annotation(text='暂无数据', x=0.5, y=0.5, showarrow=False)
            empty_fig = update_chart_layout(empty_fig)
            return [empty_fig] * 7
        df = pd.DataFrame(stock_data)
        return [create_waterfall_chart(df), create_bubble_chart(df), create_point_figure_chart(df),
                create_heatmap_chart(df), create_var_analysis_chart(df), create_drawdown_chart(df),
                create_advanced_tech_chart(df)]

 
    @app.callback(
        [Output('prediction-info', 'children'), Output('prediction-chart', 'figure')],
        [Input('stock-data-store', 'data')]
    )
    def update_prediction(stock_data):
        if stock_data is None:
            return "暂无数据", go.Figure()
        df = pd.DataFrame(stock_data)
        if len(df) < 50:
            return "数据不足（需至少50个交易日）", go.Figure()
        model, scaler, pred_next, test_result = train_and_predict(df)
        if model is None:
            return "模型训练失败（数据不足或特征异常）", go.Figure()
        y_test, y_pred, test_index = test_result
        test_dates, portfolio, benchmark, signals = generate_strategy_signals(df, y_test, y_pred, test_index)
        latest_close = df.iloc[-1]['close']
        pred_change = (pred_next - latest_close) / latest_close * 100
        info_text = f"下一个交易日预测收盘价: {pred_next:.2f} 元 (涨跌幅 {pred_change:+.2f}%)"
        if pred_change > 0.5:
            info_text += " → 买入信号"
        elif pred_change < -0.5:
            info_text += " → 卖出信号"
        else:
            info_text += " → 持有信号"
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=test_dates, y=benchmark, mode='lines', name='买入持有', line=dict(color='#ABD7FF', width=2)))
        fig.add_trace(go.Scatter(x=test_dates, y=portfolio, mode='lines', name='策略收益', line=dict(color='#FFC77D', width=2)))
        fig.update_layout(xaxis_title='日期', yaxis_title='净值',
                          legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
        fig = update_chart_layout(fig, '策略回测表现', height=350)
        return info_text, fig


    @app.callback(
        Output("chat-modal", "is_open"),
        [Input("open-chat", "n_clicks"), Input("close-chat", "n_clicks")],
        [State("chat-modal", "is_open")],
    )
    def toggle_chat_modal(open_clicks, close_clicks, is_open):
        if open_clicks or close_clicks:
            return not is_open
        return is_open


    @app.callback(
        [Output("chat-history", "children"), Output("chat-history-store", "data"), Output("chat-input", "value")],
        [Input("chat-send", "n_clicks")],
        [State("chat-input", "value"), State("chat-history-store", "data")],
        prevent_initial_call=True
    )
    def send_message(n_clicks, user_input, history):
        if not user_input:
            return dash.no_update
        if history is None:
            history = []
        history.append({"role": "user", "content": user_input})
        try:
            client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=history,
                stream=False
            )
            reply = response.choices[0].message.content
        except Exception as e:
            reply = f"API调用失败：{str(e)}"
        history.append({"role": "assistant", "content": reply})
        chat_display = []
        for msg in history:
            if msg["role"] == "user":
                chat_display.append(html.Div(dcc.Markdown(f"🧑 **你：** {msg['content']}", style={'color': '#007bff'}),
                                             style={'textAlign': 'right', 'margin': '5px 0'}))
            else:
                chat_display.append(html.Div(dcc.Markdown(f"🤖 **DeepSeek：** {msg['content']}", style={'color': '#28a745'}),
                                             style={'textAlign': 'left', 'margin': '5px 0'}))
        return chat_display, history, ""