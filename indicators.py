import numpy as np
import pandas as pd
import dash_bootstrap_components as dbc
from dash import html
from config import CUSTOM_CSS


def calculate_rsi(prices, period=14):

    deltas = np.diff(prices)
    seed = deltas[:period+1]
    up = seed[seed >= 0].sum()/period
    down = -seed[seed < 0].sum()/period
    rs = up/down if down != 0 else 100
    rsi = np.zeros_like(prices)
    rsi[:period] = 100. - 100./(1.+rs)
    
    for i in range(period, len(prices)):
        delta = deltas[i-1]
        upval = delta if delta > 0 else 0.
        downval = -delta if delta < 0 else 0.
        up = (up*(period-1) + upval)/period
        down = (down*(period-1) + downval)/period
        rs = up/down if down != 0 else 100
        rsi[i] = 100. - 100./(1.+rs)
    return rsi

def calculate_macd(prices, fast=12, slow=26, signal=9):

    exp1 = prices.ewm(span=fast, adjust=False).mean()
    exp2 = prices.ewm(span=slow, adjust=False).mean()
    macd = exp1 - exp2
    signal_line = macd.ewm(span=signal, adjust=False).mean()
    histogram = macd - signal_line
    return macd, signal_line, histogram


def generate_data_explanation(df, stock_code):
  
    from config import stocks_data
    
    if len(df) < 10:
        return "数据量不足，无法生成详细解读（需≥10个交易日）。"
    
    latest = df.iloc[-1]
    stock_name = stocks_data[stock_code]['name']
    start_date = df.iloc[0]['date'].strftime('%Y-%m-%d')
    end_date = latest['date'].strftime('%Y-%m-%d')
    total_days = len(df)
    
    start_close = df.iloc[0]['close']
    total_return = (latest['close'] - start_close) / start_close * 100
    trend_desc = "上涨" if total_return > 0 else "下跌"
    
    max_price = df['high'].max()
    min_price = df['low'].min()
    avg_price = df['close'].mean()
    
    avg_volume = df['volume'].mean()
    latest_volume = latest['volume']
    volume_desc = "高于" if latest_volume > avg_volume else "低于"
    
    short_term_window = min(5, total_days - 1)
    short_term_start = df.iloc[-short_term_window]['close']
    short_term_return = (latest['close'] - short_term_start) / short_term_start * 100
    short_term_trend = "上涨" if short_term_return > 0 else "下跌"
    
    if not pd.isna(latest['turn']):
        avg_turn = df['turn'].mean()
        turn_desc = f"当前换手率{latest['turn']:.2f}%，{('高于' if latest['turn'] > avg_turn else '低于')}期间平均换手率{avg_turn:.2f}%"
    else:
        turn_desc = "换手率数据暂缺"
    
    explanation = f"""
【{stock_name}（{stock_code}）数据解读】
分析周期：{start_date} 至 {end_date}（共{total_days}个交易日）

1. 整体趋势：期间{trend_desc}{abs(total_return):.2f}%，最高价{max_price:.2f}元，最低价{min_price:.2f}元，平均收盘价{avg_price:.2f}元。
2. 近期表现：近{short_term_window}日{short_term_trend}{abs(short_term_return):.2f}%，短期趋势{(short_term_trend + '较强' if abs(short_term_return) > 3 else '平稳')}。
3. 成交量：当前成交量{latest_volume/10000:.2f}万手，{volume_desc}期间平均成交量{avg_volume/10000:.2f}万手。
4. 流动性：{turn_desc}。
5. 价格位置：当前收盘价{latest['close']:.2f}元，{(('接近最高价' if latest['close']/max_price > 0.95 else '接近最低价') if max_price != min_price else '价格平稳')}。
    """
    return explanation.strip()

# ---------- 关键信号预警 ----------
def generate_warning_signals(df, tech_indicators):
 
    signals = []
    if len(df) < 20:
        return [{"type": "info", "text": "数据不足（需≥20个交易日）", "color": "secondary", "strength": "low"}]
    
   
    df_analysis = df.copy()
    
 
    if len(df_analysis) >= 5:
        df_analysis['vol_ma5'] = df_analysis['volume'].rolling(window=5).mean()
    if len(df_analysis) >= 20:
        df_analysis['vol_ma20'] = df_analysis['volume'].rolling(window=20).mean()
    
    if 'ma5' not in df_analysis.columns and len(df_analysis) >= 5:
        df_analysis['ma5'] = df_analysis['close'].rolling(window=5).mean()
    if 'ma20' not in df_analysis.columns and len(df_analysis) >= 20:
        df_analysis['ma20'] = df_analysis['close'].rolling(window=20).mean()
    if 'ma60' not in df_analysis.columns and len(df_analysis) >= 60:
        df_analysis['ma60'] = df_analysis['close'].rolling(window=60).mean()
    
    if 'boll_mid' not in df_analysis.columns and len(df_analysis) >= 20:
        df_analysis['boll_mid'] = df_analysis['close'].rolling(window=20).mean()
        df_analysis['boll_std'] = df_analysis['close'].rolling(window=20).std()
        df_analysis['boll_upper'] = df_analysis['boll_mid'] + 2 * df_analysis['boll_std']
        df_analysis['boll_lower'] = df_analysis['boll_mid'] - 2 * df_analysis['boll_std']
    
    latest = df_analysis.iloc[-1]
    prev = df_analysis.iloc[-2] if len(df_analysis) > 1 else latest
    
  
    if len(df_analysis) >= 5:
        five_day_return = (latest['close'] - df_analysis.iloc[-5]['close']) / df_analysis.iloc[-5]['close'] * 100
        twenty_day_return = (latest['close'] - df_analysis.iloc[-20]['close']) / df_analysis.iloc[-20]['close'] * 100 if len(df_analysis) >= 20 else 0
        sixty_day_return = (latest['close'] - df_analysis.iloc[-60]['close']) / df_analysis.iloc[-60]['close'] * 100 if len(df_analysis) >= 60 else 0
        
        if abs(five_day_return) > 8:
            trend_type = "暴涨" if five_day_return > 0 else "暴跌"
            strength = "high" if abs(five_day_return) > 12 else "medium"
            signals.append({
                "type": "trend", 
                "text": f"短期{trend_type}({five_day_return:+.1f}%)", 
                "color": "#76A06D" if five_day_return > 0 else "#AD3B32",
                "strength": strength
            })
        elif abs(five_day_return) > 5:
            trend_type = "上涨" if five_day_return > 0 else "下跌"
            signals.append({
                "type": "trend", 
                "text": f"短期{trend_type}({five_day_return:+.1f}%)", 
                "color": "#76A06D" if five_day_return > 0 else "#FFDD8F",
                "strength": "medium"
            })
        
        if (len(df_analysis) >= 60 and 
            five_day_return > 0 and twenty_day_return > 0 and sixty_day_return > 0):
            signals.append({
                "type": "trend", 
                "text": "多头排列(短中长均上涨)", 
                "color": "#76A06D",
                "strength": "high"
            })
        elif (len(df_analysis) >= 60 and 
              five_day_return < 0 and twenty_day_return < 0 and sixty_day_return < 0):
            signals.append({
                "type": "trend", 
                "text": "空头排列(短中长均下跌)", 
                "color": "#AD3B32",
                "strength": "high"
            })
 
    if 'RSI' in tech_indicators and len(df_analysis) > 14:
        rsi = calculate_rsi(df_analysis['close'].values)
        latest_rsi = rsi[-1]
        prev_rsi = rsi[-2] if len(rsi) > 1 else latest_rsi
        
        if latest_rsi > 80:
            signals.append({
                "type": "rsi", 
                "text": f"RSI极度超买({latest_rsi:.1f})", 
                "color": "#AD3B32",
                "strength": "high"
            })
        elif latest_rsi > 70:
            if prev_rsi <= 70:
                signals.append({
                    "type": "rsi", 
                    "text": f"RSI进入超买区({latest_rsi:.1f})", 
                    "color": "#F8B842",
                    "strength": "medium"
                })
            else:
                signals.append({
                    "type": "rsi", 
                    "text": f"RSI超买({latest_rsi:.1f})", 
                    "color": "#F8B842",
                    "strength": "medium"
                })
        elif latest_rsi < 20:
            signals.append({
                "type": "rsi", 
                "text": f"RSI极度超卖({latest_rsi:.1f})", 
                "color": "#76A06D",
                "strength": "high"
            })
        elif latest_rsi < 30:
            if prev_rsi >= 30:
                signals.append({
                    "type": "rsi", 
                    "text": f"RSI进入超卖区({latest_rsi:.1f})", 
                    "color": "#76A06D",
                    "strength": "medium"
                })
            else:
                signals.append({
                    "type": "rsi", 
                    "text": f"RSI超卖({latest_rsi:.1f})", 
                    "color": "#76A06D",
                    "strength": "medium"
                })
        
        if len(df_analysis) > 30:
            if (latest['close'] == df_analysis['close'].tail(30).max() and 
                latest_rsi < max(rsi[-30:])):
                signals.append({
                    "type": "divergence", 
                    "text": "顶背离(价升量缩)", 
                    "color": "#AD3B32",
                    "strength": "high"
                })
            elif (latest['close'] == df_analysis['close'].tail(30).min() and 
                  latest_rsi > min(rsi[-30:])):
                signals.append({
                    "type": "divergence", 
                    "text": "底背离(价跌量增)", 
                    "color": "#76A06D",
                    "strength": "high"
                })
    
  
    if 'MACD' in tech_indicators and len(df_analysis) > 26:
        macd, signal_line, histogram = calculate_macd(df_analysis['close'])
        latest_macd = macd.iloc[-1]
        latest_signal = signal_line.iloc[-1]
        latest_hist = histogram.iloc[-1]
        prev_macd = macd.iloc[-2]
        prev_signal = signal_line.iloc[-2]
        
        if prev_macd < prev_signal and latest_macd > latest_signal:
            strength = "high" if latest_macd > 0 else "medium"
            signals.append({
                "type": "macd", 
                "text": f"MACD金叉({latest_macd:.3f})", 
                "color": "#76A06D",
                "strength": strength
            })
        elif prev_macd > prev_signal and latest_macd < latest_signal:
            strength = "high" if latest_macd < 0 else "medium"
            signals.append({
                "type": "macd", 
                "text": f"MACD死叉({latest_macd:.3f})", 
                "color": "#AD3B32",
                "strength": strength
            })
        
        if len(df_analysis) > 1 and latest_hist > 0 and latest_hist > abs(histogram.iloc[-2]) * 1.5:
            signals.append({
                "type": "macd", 
                "text": "MACD红柱放大", 
                "color": "#76A06D",
                "strength": "medium"
            })
        elif len(df_analysis) > 1 and latest_hist < 0 and abs(latest_hist) > abs(histogram.iloc[-2]) * 1.5:
            signals.append({
                "type": "macd", 
                "text": "MACD绿柱放大", 
                "color": "#AD3B32",
                "strength": "medium"
            })
    
 
    if 'BOLL' in tech_indicators and 'boll_upper' in df_analysis.columns and 'boll_lower' in df_analysis.columns:
        if not pd.isna(latest['boll_upper']) and not pd.isna(latest['boll_lower']):
            boll_position = (latest['close'] - latest['boll_lower']) / (latest['boll_upper'] - latest['boll_lower'])
            
            if latest['close'] > latest['boll_upper']:
                signals.append({
                    "type": "boll", 
                    "text": f"突破布林上轨({boll_position:.1%})", 
                    "color": "#AD3B32",
                    "strength": "high"
                })
            elif latest['close'] < latest['boll_lower']:
                signals.append({
                    "type": "boll", 
                    "text": f"跌破布林下轨({boll_position:.1%})", 
                    "color": "#76A06D",
                    "strength": "high"
                })
            elif boll_position > 0.7:
                signals.append({
                    "type": "boll", 
                    "text": f"接近上轨({boll_position:.1%})", 
                    "color": "#F8B842",
                    "strength": "medium"
                })
            elif boll_position < 0.3:
                signals.append({
                    "type": "boll", 
                    "text": f"接近下轨({boll_position:.1%})", 
                    "color": "#8BC4FA",
                    "strength": "medium"
                })
            
            if not pd.isna(latest['boll_mid']):
                band_width = (latest['boll_upper'] - latest['boll_lower']) / latest['boll_mid']
                if band_width < 0.05:
                    signals.append({
                        "type": "boll", 
                        "text": "布林带收口(变盘在即)", 
                        "color": "#F8B842",
                        "strength": "medium"
                    })
                elif band_width > 0.15:
                    signals.append({
                        "type": "boll", 
                        "text": "布林带张口(趋势延续)", 
                        "color": "#8BC4FA",
                        "strength": "medium"
                    })
    

    if 'vol_ma5' in df_analysis.columns and 'vol_ma20' in df_analysis.columns:
        if not pd.isna(latest['vol_ma20']) and not pd.isna(latest['vol_ma5']):
            volume_ratio = latest['volume'] / latest['vol_ma20']
            
            if volume_ratio > 2.5:
                signals.append({
                    "type": "volume", 
                    "text": f"成交量巨量({volume_ratio:.1f}倍)", 
                    "color": "#F8B842",
                    "strength": "high"
                })
            elif volume_ratio > 1.8:
                signals.append({
                    "type": "volume", 
                    "text": f"成交量放量({volume_ratio:.1f}倍)", 
                    "color": "#8BC4FA",
                    "strength": "medium"
                })
            elif volume_ratio < 0.5:
                signals.append({
                    "type": "volume", 
                    "text": f"成交量缩量({volume_ratio:.1f}倍)", 
                    "color": "secondary",
                    "strength": "medium"
                })
            
            if not pd.isna(latest['vol_ma5']):
                if latest['close'] > prev['close'] and latest['volume'] > latest['vol_ma5']:
                    signals.append({
                        "type": "volume", 
                        "text": "价涨量增(健康)", 
                        "color": "#76A06D",
                        "strength": "low"
                    })
                elif latest['close'] > prev['close'] and latest['volume'] < latest['vol_ma5']:
                    signals.append({
                        "type": "volume", 
                        "text": "价涨量缩(谨慎)", 
                        "color": "#F8B842",
                        "strength": "medium"
                    })
    
   
    if len(df_analysis) > 50:
        recent_high = df_analysis['high'].tail(50).max()
        recent_low = df_analysis['low'].tail(50).min()
        
        if abs(latest['close'] - recent_high) / recent_high < 0.02:
            signals.append({
                "type": "support_resistance", 
                "text": f"接近阻力位({recent_high:.2f})", 
                "color": "#F8B842",
                "strength": "medium"
            })
        elif abs(latest['close'] - recent_low) / recent_low < 0.02:
            signals.append({
                "type": "support_resistance", 
                "text": f"接近支撑位({recent_low:.2f})", 
                "color": "#8BC4FA",
                "strength": "medium"
            })
    
 
    if 'volatility' in df_analysis.columns and len(df_analysis) >= 20:
        volatility_20 = df_analysis['volatility'].tail(20).mean()
        if volatility_20 > 5:
            signals.append({
                "type": "volatility", 
                "text": f"高波动率({volatility_20:.1f}%)", 
                "color": "#F8B842",
                "strength": "medium"
            })
        elif volatility_20 < 1:
            signals.append({
                "type": "volatility", 
                "text": f"低波动率({volatility_20:.1f}%)", 
                "color": "#8BC4FA",
                "strength": "low"
            })
    
   
    strength_order = {"high": 3, "medium": 2, "low": 1}
    signals.sort(key=lambda x: strength_order.get(x.get("strength", "low"), 0), reverse=True)
    
    if len(signals) > 6:
        signals = signals[:6]
    
    if not signals:
        signals.append({
            "type": "info", 
            "text": "指标正常，无明显交易信号", 
            "color": "secondary",
            "strength": "low"
        })
    
    return signals