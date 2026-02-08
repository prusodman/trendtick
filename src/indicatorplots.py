import pandas as pd

##### INDICATORS #####   
def plot_close (ax,close):
    ax.plot(close.index, close, label="Close", alpha=0.7)
    ax.grid(True)
    ax.legend(fontsize=8)
    
def plot_MA50 (ax,close):
    ma50 = close.rolling(window=50).mean()
    ax.plot(ma50.index, ma50, label="MA50")

def plot_MA200 (ax,close):
    ma200 = close.rolling(window=200).mean()
    ax.plot(ma200.index, ma200, label="MA200")

def plot_STD (ax,close,band,window):
    close_series = close

    ma = close_series.rolling(window).mean()
    std = close_series.rolling(window).std()

    upper_std = ma + band * std
    lower_std = ma - band * std
    
    valid = ~ma.isna()  # this keeps only rows where MA exists

    close_valid = close_series[valid]
    upper_valid = upper_std[valid]
    lower_valid = lower_std[valid]
    
    ax.plot(upper_valid.index, upper_valid, "--", label="Std+", alpha=0.15, color='blue')
    ax.plot(lower_valid.index, lower_valid, "--", label="Std-", alpha=0.15, color='blue')
    ax.fill_between(close_valid.index, lower_valid, upper_valid, alpha=0.15)

def plot_MINMAX (ax,close,window):
    close_series = close
    # Example: close_series is your Series of closing prices indexed by date
    prices = close_series.values  # numpy array for find_peaks

    # Local maxima → potential resistance
    peaks, _ = find_peaks(prices, distance=window)  # distance=5 avoids noise
    resistance_levels = prices[peaks]

    # Local minima → potential support
    troughs, _ = find_peaks(-prices, distance=window)
    support_levels = prices[troughs]

    # Corresponding dates
    resistance_dates = close_series.index[peaks]
    support_dates = close_series.index[troughs]
    
    # Mark resistance
    ax.scatter(resistance_dates, resistance_levels, color='red', label='Resistance', marker='^', s=80)

    # Mark support
    ax.scatter(support_dates, support_levels, color='green', label='Support', marker='v', s=80)

def plot_RSI(ax, close, rsi_period=14):
    
    """
    Compute Relative Strength Index (RSI)
    close: pandas Series
    period: lookback period
    returns: pandas Series of RSI
    """
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(rsi_period).mean()
    avg_loss = loss.rolling(rsi_period).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    
    # --- RSI subplot ---
    ax.plot(rsi.index, rsi, color='purple', label=f"RSI {rsi_period}")
    ax.axhline(80, color='red', linestyle='--', alpha=0.5)  # overbought
    ax.axhline(20, color='green', linestyle='--', alpha=0.5)  # oversold
    ax.set_ylabel("RSI")
    ax.set_ylim(0, 100)
    #ax.legend(fontsize=8)
    ax.grid(True)

def plot_ATR(ax,df, period=14):
    """
    Compute the Average True Range (ATR) for a DataFrame with OHLC columns.
    
    df: pandas DataFrame with columns ["Open", "High", "Low", "Close"]
    period: lookback period for ATR (default 14)
    
    Returns: pandas Series of ATR
    """
    high = df["High"]
    low = df["Low"]
    close = df["Close"]

    # True Range (TR)
    tr1 = high - low
    tr2 = (high - close.shift(1)).abs()
    tr3 = (low - close.shift(1)).abs()
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)

    # ATR = rolling mean of TR
    atr = tr.rolling(window=period).mean()
    
    ax.plot(atr.index, atr, color='orange', label=f"ATR {period}")
    ax.set_ylabel("ATR")
    ax.grid(True, color='gray', linestyle='--', alpha=0.3)
    #ax.legend(fontsize=8)
    ax.grid(True)

    
def plot_remove (ax,label):
    #ax = ax.gca()
    for line in ax.lines:
        if line.get_label() == label:
            line.remove()
            break # Exit loop once the line is found and removed 