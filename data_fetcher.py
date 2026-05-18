import pandas as pd
import akshare as ak
from config import stocks_data

def fetch_stock_data(stock_code, start_date, end_date):
 
    print(f"正在获取{stocks_data[stock_code]['name']}数据...")
    
 
    start_date_str = start_date.replace('-', '')
    end_date_str = end_date.replace('-', '')
    
   
    symbol = stock_code.split('.')[1]
    
    try:
   
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date_str,
            end_date=end_date_str,
            adjust="qfq"         
        )
        
        if df.empty:
            print("未获取到数据")
            return None
        
     
        df.rename(columns={
            '日期': 'date',
            '开盘': 'open',
            '收盘': 'close',
            '最高': 'high',
            '最低': 'low',
            '成交量': 'volume',
            '成交额': 'amount',
            '换手率': 'turn'
        }, inplace=True)
        
     
        df['date'] = pd.to_datetime(df['date'])
        df = df.drop_duplicates(subset=['date'], keep='first')
        
        numeric_cols = ['open', 'high', 'low', 'close', 'volume', 'amount', 'turn']
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        df['pct_chg'] = df['close'].pct_change() * 100
        df['volatility'] = (df['high'] - df['low']) / df['low'] * 100
        
  
        df['ma5'] = df['close'].rolling(window=5).mean()
        df['ma20'] = df['close'].rolling(window=20).mean()
        df['ma60'] = df['close'].rolling(window=60).mean()
        

        df['boll_mid'] = df['close'].rolling(window=20).mean()
        df['boll_std'] = df['close'].rolling(window=20).std()
        df['boll_upper'] = df['boll_mid'] + 2 * df['boll_std']
        df['boll_lower'] = df['boll_mid'] - 2 * df['boll_std']
        
     
        df['name'] = stocks_data[stock_code]['name']
        df['code'] = stock_code
        
        print(f"{stocks_data[stock_code]['name']}数据获取成功！共{len(df)}条记录")
        return df
        
    except Exception as e:
        print(f"akshare 数据获取错误: {e}")
        return None