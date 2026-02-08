import yfinance as yf
import pandas as pd

##### DATA INPUT #####
def pull_OHLC(ticker,p,i):
    """
    Download the last 10 years of daily OHLC data for a ticker,
    save to CSV, and return the DataFrame.
    """
    # Download last 10 years of daily data
    data = yf.download(
        ticker,
        period=p,
        interval=i,
        auto_adjust=False
    )

    # Keep only necessary columns
    ohlc = data[["Open", "High", "Low", "Close"]]
    
    # Ensure numeric (in case of any missing types)
    ohlc = ohlc.apply(pd.to_numeric, errors='coerce')

    # Save to CSV
    csv_filename = f"../data/{ticker}_OHLC.csv"
    ohlc.to_csv(csv_filename)
    print("Saved to " + csv_filename)

def csv_OHLC(csvname):
    """
    Load a CSV with extra metadata rows before the real OHLC data.
    Automatically finds the first row with a valid date and returns a clean OHLC DataFrame.
    """
    # Read everything as strings first
    df_raw = pd.read_csv(csvname, header=None, dtype=str)
    
    # Find the first row that looks like a date
    for i, val in enumerate(df_raw.iloc[:,0]):
        try:
            pd.to_datetime(val)
            first_data_row = i
            break
        except:
            continue
    
    # Now read CSV again, skipping metadata
    df = pd.read_csv(csvname, skiprows=first_data_row, parse_dates=[0], index_col=0)
    
    df.columns = ["Open", "High", "Low", "Close"]
    
    # Convert all columns to numeric (coerce errors to NaN)
    df = df.apply(pd.to_numeric, errors='coerce')
    
    print("Retrieved " + csvname)
    return df