import pandas as pd

##### SIGNALS #####
def generate_trading_signals(df):
    """
    df: OHLC DataFrame with columns ["Open","High","Low","Close"]
    
    Computes SMA50/200, Bollinger Bands, RSI14, ATR14,
    and prints simple signals for each day.
    
    Returns: DataFrame with indicators + signal column
    """
    df = df.copy()
    
    # --- Moving Averages ---
    df["SMA50"] = df["Close"].rolling(50).mean()
    df["SMA200"] = df["Close"].rolling(200).mean()
    
    # --- Bollinger Bands ---
    ma20 = df["Close"].rolling(20).mean()
    std20 = df["Close"].rolling(20).std()
    df["BB_upper"] = ma20 + 2*std20
    df["BB_lower"] = ma20 - 2*std20
    
    # --- RSI14 ---
    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs = avg_gain / avg_loss
    df["RSI14"] = 100 - (100 / (1 + rs))
    
    # --- ATR14 ---
    tr1 = df["High"] - df["Low"]
    tr2 = (df["High"] - df["Close"].shift(1)).abs()
    tr3 = (df["Low"] - df["Close"].shift(1)).abs()
    df["TR"] = pd.concat([tr1,tr2,tr3], axis=1).max(axis=1)
    df["ATR14"] = df["TR"].rolling(14).mean()
    
    # --- Signals ---
    signals = []
    for i, row in df.iterrows():
        signal = ""
        
        # Trend check
        if row["SMA50"] > row["SMA200"]:
            trend = "Uptrend"
        else:
            trend = "Downtrend"
        
        # Price vs Bollinger + RSI
        if row["Close"] < row["BB_lower"] and row["RSI14"] < 30:
            signal = "Buy Zone"
        elif row["Close"] > row["BB_upper"] and row["RSI14"] > 70:
            signal = "Sell Zone"
        elif trend == "Uptrend" and row["Close"] > row["SMA50"]:
            signal = "Trend Continuation Buy"
        elif trend == "Downtrend" and row["Close"] < row["SMA50"]:
            signal = "Trend Continuation Sell"
        else:
            signal = "Neutral"
        
        signals.append(signal)
    
    df["Signal"] = signals
    return df

def plot_signals (ax,df):
    buy_signals = df[df["Signal"] == "Buy Zone"]
    sell_signals = df[df["Signal"] == "Sell Zone"]
    
    ax.scatter(buy_signals.index, buy_signals["Close"], marker="^", color="green", s=40, label="Buy Zone")
    ax.scatter(sell_signals.index, sell_signals["Close"], marker="v", color="red", s=40, label="Sell Zone")
    
     # Minor signals: Trend Continuation Buy/Sell
    trend_buy = df[df["Signal"] == "Trend Continuation Buy"]
    trend_sell = df[df["Signal"] == "Trend Continuation Sell"]
    ax.scatter(trend_buy.index, trend_buy["Close"], marker="^", color="lime", s=20, alpha=0.5, label="Trend Buy")
    ax.scatter(trend_sell.index, trend_sell["Close"], marker="v", color="orange", s=20, alpha=0.5, label="Trend Sell")