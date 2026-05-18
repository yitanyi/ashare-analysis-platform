import os
from datetime import datetime, timedelta

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY")
if not DEEPSEEK_API_KEY:
    raise ValueError("DEEPSEEK_API_KEY environment variable not set")
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"  # DeepSeek官方API地址

CUSTOM_CSS = {
    'background': "linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%)",
    'accent-gradient': 'linear-gradient(90deg, #4facfe 0%, #00f2fe 100%)',
    'card-bg': "rgba(26, 26, 46, 0.85)",
    'card-border': '1.3px solid #F0C420',
    'border-radius': '15px',
    'transition': 'border-radius 0.3s ease, box-shadow 0.3s ease, background 0.3s ease',
    'text-color': '#e2e8f0',
    'highlight-color': '#4facfe',
    'positive-color': '#00c853',
    'negative-color': '#ff1744',
    'font-family': '"SimSun", "Times New Roman", serif'
}


stocks_data = {
    "sh.000001": {"name": "上证指数", "market": "SH"},
    "sz.399001": {"name": "深证成指", "market": "SZ"},
    "sz.399006": {"name": "创业板指", "market": "SZ"},
    "sh.600519": {"name": "贵州茅台", "market": "SH"},
    "sz.000858": {"name": "五粮液", "market": "SZ"},
    "sh.601318": {"name": "中国平安", "market": "SH"},
    "sz.000333": {"name": "美的集团", "market": "SZ"},
    "sh.600036": {"name": "招商银行", "market": "SH"},
    "sz.000002": {"name": "万科A", "market": "SZ"},
    "sh.601166": {"name": "兴业银行", "market": "SH"},
    "sz.000651": {"name": "格力电器", "market": "SZ"},
    "sh.601888": {"name": "中国中免", "market": "SH"},
    "sz.300059": {"name": "东方财富", "market": "SZ"},
    "sh.600276": {"name": "恒瑞医药", "market": "SH"},
    "sz.300750": {"name": "宁德时代", "market": "SZ"},
    "sh.601398": {"name": "工商银行", "market": "SH"},
    "sh.601857": {"name": "中国石油", "market": "SH"},
    "sh.601288": {"name": "农业银行", "market": "SH"},
    "sh.600900": {"name": "长江电力", "market": "SH"},
    "sz.002415": {"name": "海康威视", "market": "SZ"},
    "sh.601328": {"name": "交通银行", "market": "SH"},
    "sz.000063": {"name": "中兴通讯", "market": "SZ"},
    "sh.600028": {"name": "中国石化", "market": "SH"},
    "sz.000001": {"name": "平安银行", "market": "SZ"},
    "sh.601988": {"name": "中国银行", "market": "SH"},
    "sz.002304": {"name": "洋河股份", "market": "SZ"},
    "sh.600016": {"name": "民生银行", "market": "SH"},
    "sz.000568": {"name": "泸州老窖", "market": "SZ"},
    "sh.601668": {"name": "中国建筑", "market": "SH"},
    "sz.300122": {"name": "智飞生物", "market": "SZ"},
    "sh.600030": {"name": "中信证券", "market": "SH"},
    "sz.000725": {"name": "京东方A", "market": "SZ"},
    "sh.601601": {"name": "中国太保", "market": "SH"},
    "sz.002475": {"name": "立讯精密", "market": "SZ"},
    "sh.600887": {"name": "伊利股份", "market": "SH"},
    "sz.000538": {"name": "云南白药", "market": "SZ"},
    "sh.601818": {"name": "光大银行", "market": "SH"},
    "sz.000895": {"name": "双汇发展", "market": "SZ"},
    "sh.601088": {"name": "中国神华", "market": "SH"},
    "sz.300124": {"name": "汇川技术", "market": "SZ"},
    "sh.600000": {"name": "浦发银行", "market": "SH"},
    "sz.000066": {"name": "中国长城", "market": "SZ"},
    "sh.600104": {"name": "上汽集团", "market": "SH"},
    "sz.000977": {"name": "浪潮信息", "market": "SZ"},
    "sh.601899": {"name": "紫金矿业", "market": "SH"},
    "sz.002142": {"name": "宁波银行", "market": "SZ"},
    "sh.601939": {"name": "建设银行", "market": "SH"},
    "sz.000100": {"name": "TCL科技", "market": "SZ"},
    "sh.601628": {"name": "中国人寿", "market": "SH"},
    "sz.002352": {"name": "顺丰控股", "market": "SZ"},
    "sh.600585": {"name": "海螺水泥", "market": "SH"},
    "sz.000625": {"name": "长安汽车", "market": "SZ"},
    "sh.601766": {"name": "中国中车", "market": "SH"},
    "sz.002230": {"name": "科大讯飞", "market": "SZ"},
    "sh.600309": {"name": "万华化学", "market": "SH"},
    "sz.000783": {"name": "长江证券", "market": "SZ"},
    "sh.601998": {"name": "中信银行", "market": "SH"},
    "sz.002024": {"name": "苏宁易购", "market": "SZ"},
    "sh.601800": {"name": "中国交建", "market": "SH"},
    "sz.000157": {"name": "中联重科", "market": "SZ"},
    "sh.601186": {"name": "中国铁建", "market": "SH"},
    "sz.002008": {"name": "大族激光", "market": "SZ"},
    "sh.600048": {"name": "保利发展", "market": "SH"},
    "sz.000338": {"name": "潍柴动力", "market": "SZ"},
    "sh.601211": {"name": "国泰君安", "market": "SH"},
    "sz.002027": {"name": "分众传媒", "market": "SZ"},
    "sh.600837": {"name": "海通证券", "market": "SH"},
    "sz.000876": {"name": "新希望", "market": "SZ"},
    "sh.601688": {"name": "华泰证券", "market": "SH"},
    "sz.002044": {"name": "美年健康", "market": "SZ"},
    "sh.600196": {"name": "复星医药", "market": "SH"},
    "sz.000423": {"name": "东阿阿胶", "market": "SZ"},
    "sh.601111": {"name": "中国国航", "market": "SH"},
    "sz.000069": {"name": "华侨城A", "market": "SZ"},
    "sh.600050": {"name": "中国联通", "market": "SH"},
    "sz.000039": {"name": "中集集团", "market": "SZ"},
    "sh.601390": {"name": "中国中铁", "market": "SH"},
    "sz.000728": {"name": "国元证券", "market": "SZ"},
    "sh.600029": {"name": "南方航空", "market": "SH"},
    "sz.000559": {"name": "万向钱潮", "market": "SZ"}
}


TECHNICAL_INDICATORS = [
    {'label': '移动平均线 (MA)', 'value': 'MA'},
    {'label': '相对强弱指数 (RSI)', 'value': 'RSI'},
    {'label': 'MACD', 'value': 'MACD'},
    {'label': '布林带 (Bollinger Bands)', 'value': 'BOLL'},
    {'label': '随机指标 (KDJ)', 'value': 'KDJ'}
]


STOCK_NEWS = [
    {
        "title": "收盘快报 | 三大指数小幅上涨，科创50指数涨3.38%",
        "url": "https://news.qq.com/rain/a/20250922A04OSV00",
        "source": "读特新闻"
    },
    {
        "title": "贵州茅台：2024年第一季度净利润240.65亿元 同比增长15.73%",
        "url": "https://finance.sina.cn/2024-04-27/detail-inatfvfy5964277.d.html",
        "source": "新浪财经"
    },
    {
        "title": "证监会发布《关于完善上市公司退市后监管工作的指导意见》",
        "url": "http://www.csrc.gov.cn/csrc/c100028/c2381253/content.shtml",
        "source": "中国证券监督管理委员会"
    },
    {
        "title": "独家丨宁德时代麒麟电池已量产，同体积比4680电量高13%",
        "url": "https://www.thepaper.cn/newsDetail_forward_22384071",
        "source": "澎湃新闻"
    },
    {
        "title": "央行：灵活把握政策实施的力度和节奏 保持流动性充裕",
        "url": "https://finance.cnr.cn/ycbd/20250509/t20250509_527164423.shtml",
        "source": "央广网财经"
    }
]