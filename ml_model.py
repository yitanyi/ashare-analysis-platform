import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

def prepare_features(df, target_col='close', lookback=5):
 
    data = df.copy()
  
    data['return_1d'] = data['close'].pct_change()
    data['return_5d'] = data['close'].pct_change(5)
    data['ma5'] = data['close'].rolling(5).mean()
    data['ma20'] = data['close'].rolling(20).mean()
    data['vol_ratio'] = data['volume'] / data['volume'].rolling(5).mean()
    data['close_to_ma5'] = data['close'] / data['ma5'] - 1
    data['close_to_ma20'] = data['close'] / data['ma20'] - 1
 
    delta = data['close'].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss
    data['rsi'] = 100 - (100 / (1 + rs))
    
    data.dropna(inplace=True)
    
    feature_cols = ['return_1d', 'return_5d', 'vol_ratio', 'close_to_ma5', 
                    'close_to_ma20', 'rsi']
    X = data[feature_cols]
    y = data[target_col].shift(-1)
    X = X[:-1]
    y = y[:-1]
    return X, y, feature_cols, data.iloc[-1][feature_cols].values.reshape(1, -1)

def train_and_predict(df):
   
    X, y, feature_cols, latest_features = prepare_features(df)
    if len(X) < 30:
        return None, None, None, None
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    latest_scaled = scaler.transform(latest_features)
    
    model = LinearRegression()
    model.fit(X_train_scaled, y_train)
    pred_next = model.predict(latest_scaled)[0]
    y_pred = model.predict(X_test_scaled)
    return model, scaler, pred_next, (y_test, y_pred, X_test.index)

def generate_strategy_signals(df, y_test, y_pred, test_index):
  
    test_dates = df.loc[test_index, 'date'].values
    test_actual_prices = df.loc[test_index, 'close'].values
    
    signals = []
    for i in range(len(y_pred)-1):
        pred_change = (y_pred[i] - test_actual_prices[i]) / test_actual_prices[i]
        if pred_change > 0.005:
            signals.append(1)
        elif pred_change < -0.005:
            signals.append(-1)
        else:
            signals.append(0)
    signals.append(0)
    
    position = 0
    cash = 1.0
    holding = 0.0
    portfolio_value = []
    for i in range(len(signals)):
        price = test_actual_prices[i]
        if signals[i] == 1 and position == 0:
            holding = cash / price
            cash = 0
            position = 1
        elif signals[i] == -1 and position == 1:
            cash = holding * price
            holding = 0
            position = 0
        total = cash + holding * price
        portfolio_value.append(total)
    
    benchmark = test_actual_prices / test_actual_prices[0]
    return test_dates, portfolio_value, benchmark, signals