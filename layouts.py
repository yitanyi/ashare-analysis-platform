# layouts.py
from datetime import datetime, timedelta
import dash_bootstrap_components as dbc
from dash import dcc, html
from config import CUSTOM_CSS, stocks_data, TECHNICAL_INDICATORS


BACKGROUND_IMAGE = None

def set_background_image(img_base64):
    global BACKGROUND_IMAGE
    BACKGROUND_IMAGE = img_base64

def create_layout():
 
    chart_card_style = {
        'backgroundColor': CUSTOM_CSS['card-bg'],
        'border': CUSTOM_CSS['card-border'],
        'borderRadius': CUSTOM_CSS['border-radius'],
        'boxShadow': '0 4px 20px 0 rgba(0, 0, 0, 0.5)',
        'marginBottom': '10px',
        'overflow': 'hidden',
        'transition': CUSTOM_CSS['transition'],
        'className': 'animated-card'
    }
    
  
    control_card_style = {
        'backgroundColor': CUSTOM_CSS['card-bg'],
        'border': CUSTOM_CSS['card-border'],
        'borderRadius': CUSTOM_CSS['border-radius'],
        'boxShadow': '0 4px 20px 0 rgba(0, 0, 0, 0.5)',
        'padding': '10px',
        'position': 'relative',
        'zIndex': 1000,
        'transition': CUSTOM_CSS['transition']
    }
    
 
    current_price_style = {
        'background': CUSTOM_CSS['accent-gradient'],
        'borderRadius': CUSTOM_CSS['border-radius'],
        'border': CUSTOM_CSS['card-border'],
        'boxShadow': '0 4px 15px 0 rgba(130, 125, 243, 0.3)',
        'padding': '15px',
        'textAlign': 'center',
        'color': 'white',
        'zIndex': 1,
        'transition': CUSTOM_CSS['transition'],
        'className': 'metric-card'
    }
    price_change_style = {
        'background': CUSTOM_CSS['accent-gradient'],
        'borderRadius': CUSTOM_CSS['border-radius'],
        'border': CUSTOM_CSS['card-border'],
        'boxShadow': '0 4px 15px 0 rgba(228, 176, 240, 0.3)',
        'padding': '15px',
        'textAlign': 'center',
        'color': 'white',
        'zIndex': 1,
        'transition': CUSTOM_CSS['transition']
    }
    volume_style = {
        'background': CUSTOM_CSS['accent-gradient'],
        'borderRadius': CUSTOM_CSS['border-radius'],
        'border': CUSTOM_CSS['card-border'],
        'boxShadow': '0 4px 15px 0 rgba(132, 215, 185, 0.3)',
        'padding': '15px',
        'textAlign': 'center',
        'color': 'white',
        'zIndex': 1,
        'transition': CUSTOM_CSS['transition']
    }
    turnover_style = {
        'background': CUSTOM_CSS['accent-gradient'],
        'borderRadius': CUSTOM_CSS['border-radius'],
        'border': CUSTOM_CSS['card-border'],
        'boxShadow': '0 4px 15px 0 rgba(32, 180, 228, 0.3)',
        'padding': '15px',
        'textAlign': 'center',
        'color': 'white',
        'zIndex': 1,
        'transition': CUSTOM_CSS['transition']
    }
    
    header_style = {
        'background': 'rgba(26, 25, 30, 0.8)',
        'border': CUSTOM_CSS['card-border'],
        'borderRadius': CUSTOM_CSS['border-radius'],
        'padding': '15px',
        'marginBottom': '15px'
    }
    
    return html.Div([
      
        dbc.Row([
            dbc.Col([
                html.Div([
                    html.H1("股海掘金——A股大数据智能分析平台", className="text-center mb-2 main-title", 
                           style={'color': '#F0C420', 'fontWeight': 650, 'fontSize': '2rem',  
                                  'fontFamily': '"Microsoft YaHei", "微软雅黑", sans-serif'}),
                    html.Div([
                        dbc.Button("使用说明", id="open-help", color="info", outline=True, className="me-2", size="sm"),
                        dbc.Button("导出数据", id="export-data", color="success", outline=True, className="me-2", size="sm"),
                        dbc.Button("深色/浅色模式", id="theme-toggle", color="secondary", outline=True, size="sm"),
                        dbc.Button(html.Span("▶ 详细图表", style={'fontWeight': 'bold'}), id="page-toggle", 
                                   color="warning", outline=True, className="me-2", size="sm",
                                   style={'transition': 'all 0.3s ease'}),
                        dbc.Button(html.I(className="fas fa-comment"), id="open-chat", color="info", outline=True, className="me-2", size="sm"),
                    ], className="d-flex justify-content-center")
                ], style=header_style)
            ], width=12)
        ]),
        
      
        dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle("使用说明")),
            dbc.ModalBody([
                html.H5("功能特点"),
                html.Ul([
                    html.Li("选择不同股票代码查看实时行情数据"),
                    html.Li("自定义时间范围分析历史走势"),
                    html.Li("查看K线图、成交量和技术指标"),
                    html.Li("分析涨跌幅分布和波动率"),
                    html.Li("进行季节性分解分析"),
                    html.Li("比较不同股票表现"),
                    html.Li("导出数据为CSV格式")
                ]),
                html.H5("操作指南"),
                html.P("1. 从下拉菜单选择股票代码"),
                html.P("2. 设置时间范围（默认最近一年）"),
                html.P("3. 点击'查询数据'按钮获取数据"),
                html.P("4. 使用技术指标下拉菜单选择不同指标"),
                html.P("5. 点击'添加对比股票'可以同时查看多只股票"),
                html.P("6. 使用'导出数据'按钮下载当前数据")
            ]),
            dbc.ModalFooter(dbc.Button("关闭", id="close-help", className="ms-auto", n_clicks=0)),
        ], id="help-modal", size="lg", is_open=False),
        
    
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                html.Label("选择股票:", style={'color': 'white', 'fontWeight': 'bold'}),
                                dcc.Dropdown(
                                    id='stock-selector',
                                    options=[{'label': f"{v['name']} ({k})", 'value': k} for k, v in stocks_data.items()],
                                    value='sh.000001',
                                    clearable=False,
                                    style={'color': 'black', 'marginBottom': '5px', 'backgroundColor': 'rgba(255, 255, 255, 0.7)',
                                           'zIndex': 1001, 'borderRadius': '10px'}
                                ),
                            ], md=3),
                            dbc.Col([
                                html.Label("对比股票:", style={'color': 'white', 'fontWeight': 'bold'}),
                                dcc.Dropdown(
                                    id='compare-selector',
                                    options=[{'label': f"{v['name']} ({k})", 'value': k} for k, v in stocks_data.items()],
                                    multi=True,
                                    placeholder="选择对比股票...",
                                    style={'color': 'black', 'marginBottom': '5px', 'backgroundColor': 'rgba(255, 255, 255, 0.7)',
                                           'zIndex': 1000, 'borderRadius': '10px'}
                                ),
                            ], md=3),
                            dbc.Col([
                                html.Label("选择时间范围:", style={'color': 'white', 'fontWeight': 'bold'}),
                                dcc.DatePickerRange(
                                    id='date-picker',
                                    min_date_allowed=datetime(2010, 1, 1),
                                    max_date_allowed=datetime.now(),
                                    start_date=datetime.now() - timedelta(days=365),
                                    end_date=datetime.now(),
                                    display_format='YYYY-MM-DD',
                                    style={'backgroundColor': 'rgba(255, 255, 255, 0.7)', 'borderRadius': '5px',
                                           'padding': '5px', 'zIndex': 1001, 'borderRadius': '10px'}
                                ),
                            ], md=4),
                            dbc.Col([
                                html.Label(" ", style={'visibility': 'hidden'}),
                                dbc.Button("查询数据", id='fetch-button', color="primary", className="w-100 animated-button",
                                          style={'background': '#A1BBA1', 'border': 'none', 'fontWeight': 'bold', 'height': '40px'})
                            ], md=2)
                        ]),
                        dbc.Row([
                            dbc.Col([
                                html.Label("技术指标:", style={'color': 'white', 'fontWeight': 'bold', 'marginTop': '10px'}),
                                dcc.Dropdown(
                                    id='tech-indicator-selector',
                                    options=TECHNICAL_INDICATORS,
                                    value=['MA'],
                                    multi=True,
                                    style={'color': 'black', 'backgroundColor': 'rgba(255, 255, 255, 0.7)',
                                           'zIndex': 999, 'borderRadius': '10px'}
                                ),
                            ], md=6),
                            dbc.Col([
                                html.Label("图表样式:", style={'color': 'white', 'fontWeight': 'bold', 'marginTop': '10px'}),
                                dbc.RadioItems(
                                    id='chart-style-selector',
                                    options=[{'label': '蜡烛图', 'value': 'candle'}, {'label': '线图', 'value': 'line'},
                                             {'label': '面积图', 'value': 'area'}],
                                    value='candle',
                                    inline=True,
                                    style={'color': 'white'}
                                ),
                            ], md=6),
                        ])
                    ])
                ], style=control_card_style)
            ], md=12)
        ], className="mb-4", style={'position': 'relative', 'zIndex': 1000}),
        
      
        dcc.Loading(id="loading-1", type="circle", color=CUSTOM_CSS['highlight-color'],
                    children=html.Div(id="loading-output", style={'color': 'white'})),
        
      
        dcc.Store(id='current-page-store', data='page1'),
        
    
        html.Div(id="tab-content", children=[
         
            html.Div(id="page1-content", children=[
                dbc.Row([
                    dbc.Col([
                        dbc.Card([dbc.CardBody([html.H5("当前价格", className="card-title", style={'fontSize': '1rem', 'marginBottom': '10px', 'color': 'white', 'fontWeight': 'bold'}),
                                                html.H3(id="current-price", className="card-text metric-card", children="--", 
                                                       style={'fontSize': '1.8rem', 'margin': '0', 'color': 'white', 'fontWeight': 'bold'})])], style=current_price_style)
                    ], md=3, className="mb-3"),
                    dbc.Col([
                        dbc.Card([dbc.CardBody([html.H5("涨跌幅", className="card-title", style={'fontSize': '1rem', 'marginBottom': '10px', 'color': 'white', 'fontWeight': 'bold'}),
                                                html.H3(id="price-change", className="card-text metric-card", children="--", 
                                                       style={'fontSize': '1.8rem', 'margin': '0', 'color': 'white', 'fontWeight': 'bold'})])], style=price_change_style)
                    ], md=3, className="mb-3"),
                    dbc.Col([
                        dbc.Card([dbc.CardBody([html.H5("成交量", className="card-title", style={'fontSize': '1rem', 'marginBottom': '10px', 'color': 'white', 'fontWeight': 'bold'}),
                                                html.H3(id="volume", className="card-text metric-card", children="--", 
                                                       style={'fontSize': '1.8rem', 'margin': '0', 'color': 'white', 'fontWeight': 'bold'})])], style=volume_style)
                    ], md=3, className="mb-3"),
                    dbc.Col([
                        dbc.Card([dbc.CardBody([html.H5("换手率", className="card-title", style={'fontSize': '1rem', 'marginBottom': '10px', 'color': 'white', 'fontWeight': 'bold'}),
                                                html.H3(id="turnover", className="card-text metric-card", children="--", 
                                                       style={'fontSize': '1.8rem', 'margin': '0', 'color': 'white', 'fontWeight': 'bold'})])], style=turnover_style)
                    ], md=3, className="mb-3")
                ], className="mb-4", style={'position': 'relative', 'zIndex': 1}),
                
             
                dbc.Row([
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader([html.H4("数据解读", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})],
                                          style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}),
                            dbc.CardBody([html.Div(id="data-explanation", style={'color': CUSTOM_CSS['text-color'], 'lineHeight': '1.8', 'fontSize': '1rem', 'whiteSpace': 'pre-line'})])
                        ], style=chart_card_style)
                    ], md=6, className="mb-4"),
                    dbc.Col([
                        dbc.Card([
                            dbc.CardHeader([html.H4("关键信号预警", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})],
                                          style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}),
                            dbc.CardBody([
                                html.Div(id="warning-signals", style={'display': 'flex', 'flexWrap': 'wrap', 'gap': '12px', 'alignItems': 'center', 'marginBottom': '80px'}),
                                html.Div([
                                    html.A(id="news-title", children="加载中...", href="#", target="_blank",
                                           style={'display': 'block', 'color': CUSTOM_CSS['highlight-color'], 'fontSize': '1rem',
                                                  'fontWeight': 'bold', 'marginBottom': '5px', 'textDecoration': 'none', 'transition': 'opacity 0.5s ease'}),
                                    html.Div(id="news-source", children="", style={'color': 'rgba(255,255,255,0.6)', 'fontSize': '0.85rem'}),
                                    html.Div("（新闻自动切换，点击查看详情）", style={'color': 'rgba(255,255,255,0.4)', 'fontSize': '0.75rem', 'marginTop': '8px'})
                                ], style={'padding': '10px', 'borderTop': f'1px dashed {CUSTOM_CSS["card-border"].split(" ")[1]}', 'opacity': 0.9})
                            ])
                        ], style=chart_card_style)
                    ], md=6, className="mb-4")
                ])
            ]),
          
            html.Div(id="page2-content", children=[
                dbc.Row([
                  
                    dbc.Col([
                        dbc.Card([
                            dbc.CardBody([
                                dbc.ButtonGroup([
                                    dbc.Button("K线图与涨跌幅分布", id="sidebar-btn-row1", color="secondary", size="sm", class_name="mb-4 d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#C7C3FF', 'boxShadow': '0 4px 15px 0 rgba(130, 125, 243, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                    dbc.Button("技术指标与波动率", id="sidebar-btn-row2", color="secondary", size="sm", class_name="mb-4 d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#FFEDE9', 'boxShadow': '0 4px 15px 0 rgba(130, 125, 243, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                    dbc.Button("季节性分析与数据", id="sidebar-btn-row3", color="secondary", size="sm", class_name="mb-4 d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#EBBBD8', 'boxShadow': '0 4px 15px 0 rgba(130, 125, 243, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                    dbc.Button("股票对比", id="sidebar-btn-row4", color="secondary", size="sm", class_name="mb-4 d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#E8E7FF', 'boxShadow': '0 4px 15px 0 rgba(130, 125, 243, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                    dbc.Button("价格冲击", id="sidebar-btn-row5", color="secondary", size="sm", class_name="mb-4 d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#BABECB', 'boxShadow': '0 4px 15px 0 rgba(255, 215, 0, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                    dbc.Button("波动率分析与上涨下跌", id="sidebar-btn-row6", color="secondary", size="sm", class_name="mb-4 d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#F2E9FF', 'boxShadow': '0 4px 15px 0 rgba(50, 205, 50, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                    dbc.Button("收益率相关性与风险分析", id="sidebar-btn-row7", color="secondary", size="sm", class_name="mb-4 d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#947FC6', 'boxShadow': '0 4px 15px 0 rgba(255, 99, 71, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                    dbc.Button("最大回撤与高级技术指标", id="sidebar-btn-row8", color="secondary", size="sm", class_name="mb-4 d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#D7ABEC', 'boxShadow': '0 4px 15px 0 rgba(147, 112, 219, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                    dbc.Button("机器学习策略", id="sidebar-btn-row9", color="secondary", size="sm", class_name="d-block sidebar-button",
                                               style={'border': CUSTOM_CSS['card-border'], 'borderRadius': '10px', 'background': '#C0C0C0', 'boxShadow': '0 4px 15px 0 rgba(255, 215, 0, 0.3)', 'color': 'black', 'transition': 'all 0.3s ease-in-out'}),
                                ], vertical=True)
                            ])
                        ], style={'backgroundColor': CUSTOM_CSS['card-bg'], 'border': CUSTOM_CSS['card-border'], 'borderRadius': CUSTOM_CSS['border-radius'], 'height': '100%', 'marginBottom': '5px'})
                    ], md=2),
                  
                    dbc.Col([
                        dbc.Row(id="chart-row1", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("K线图与成交量", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='candlestick-chart', style={'height': '405px'})])], style=chart_card_style)], md=8),
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("涨跌幅分布", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='returns-distribution', style={'height': '405px'})])], style=chart_card_style)], md=4)
                        ], style={'display': 'none'}),
                        dbc.Row(id="chart-row2", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("技术指标", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='technical-indicators', style={'height': '405px'})])], style=chart_card_style)], md=6),
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("波动率分析", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='volatility-chart', style={'height': '405px'})])], style=chart_card_style)], md=6)
                        ], style={'display': 'none'}),
                        dbc.Row(id="chart-row3", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("季节性分析", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='seasonal-decomposition', style={'height': '405px'})])], style=chart_card_style)], md=7),
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("近期数据", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([html.Div(id='data-table-container', style={'height': '405px', 'overflowY': 'scroll'})])], style=chart_card_style)], md=5)
                        ], style={'display': 'none'}),
                        dbc.Row(id="chart-row4", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("股票对比", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='comparison-chart', style={'height': '405px'})])], style=chart_card_style)], md=12)
                        ], style={'display': 'none'}),
                        dbc.Row(id="chart-row5", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("价格冲击分析", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='waterfall-chart', style={'height': '405px'})])], style=chart_card_style)], md=12)
                        ], style={'display': 'none'}),
                        dbc.Row(id="chart-row6", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("波动率分析", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='bubble-chart', style={'height': '405px'})])], style=chart_card_style)], md=6),
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("上涨与下跌", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='point-figure-chart', style={'height': '405px'})])], style=chart_card_style)], md=6)
                        ], style={'display': 'none'}),
                        dbc.Row(id="chart-row7", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("相关性热力图", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='heatmap-chart', style={'height': '405px'})])], style=chart_card_style)], md=6),
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("在险价值分析", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='var-analysis-chart', style={'height': '405px'})])], style=chart_card_style)], md=6)
                        ], style={'display': 'none'}),
                        dbc.Row(id="chart-row8", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("最大回撤演变图", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='drawdown-chart', style={'height': '405px'})])], style=chart_card_style)], md=6),
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("高级技术指标", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([dcc.Graph(id='advanced-tech-chart', style={'height': '405px'})])], style=chart_card_style)], md=6)
                        ], style={'display': 'none'}),
                        dbc.Row(id="chart-row9", children=[
                            dbc.Col([dbc.Card([dbc.CardHeader([html.H4("机器学习预测", style={'color': '#F0C420', 'margin': '0', 'fontWeight': 'bold'})], style={'backgroundColor': 'rgba(0,0,0,0.3)', 'borderBottom': CUSTOM_CSS['card-border']}), dbc.CardBody([html.Div(id='prediction-info', style={'marginBottom': '10px', 'color': 'white', 'fontSize': '1.2rem'}), dcc.Graph(id='prediction-chart', style={'height': '350px'})])], style=chart_card_style)], md=12)
                        ], style={'display': 'none'}),
                    ], md=10)
                ]),
                dcc.Store(id="active-chart-row", data="row1")
            ], style={'display': 'none'})
        ]),
        
      
        dcc.Store(id='stock-data-store'),
        dcc.Store(id='comparison-data-store'),
        dcc.Store(id='news-index-store', data=0),
        dcc.Interval(id='news-interval', interval=5*1000, n_intervals=0, disabled=False),
        dcc.Download(id="download-dataframe-csv"),
        
     
        dbc.Modal([
            dbc.ModalHeader(dbc.ModalTitle("DeepSeek AI 股票助手")),
            dbc.ModalBody([
                html.Div(id="chat-history", style={'height': '300px', 'overflowY': 'scroll', 'border': '1px solid #ccc', 'padding': '10px', 'marginBottom': '10px', 'backgroundColor': '#f8f9fa', 'color': 'black'}),
                dbc.InputGroup([dbc.Textarea(id="chat-input", placeholder="输入你的问题...", style={'resize': 'none'}), dbc.Button("发送", id="chat-send", color="primary")])
            ]),
            dbc.ModalFooter(dbc.Button("关闭", id="close-chat", className="ms-auto")),
        ], id="chat-modal", size="lg", is_open=False),
        dcc.Store(id='chat-history-store', data=[]),
        
    ], style={
        'backgroundImage': f'url("{BACKGROUND_IMAGE}")' if BACKGROUND_IMAGE else CUSTOM_CSS['background'],
        'backgroundSize': 'cover',
        'backgroundPosition': 'center' if BACKGROUND_IMAGE else 'initial',
        'backgroundAttachment': 'fixed' if BACKGROUND_IMAGE else 'initial',
        'backgroundRepeat': 'no-repeat' if BACKGROUND_IMAGE else 'initial',
        'padding': '20px',
        'minHeight': '100vh',
        'fontFamily': CUSTOM_CSS['font-family'],
        'backdropFilter': 'blur(10px)' if BACKGROUND_IMAGE else 'initial'
    }, id='main-container')