from statsmodels.tsa.arima.model import ARIMA
from pmdarima import auto_arima
import pandas as pd

##### FORECAST MODELS #####
def model_ARIMA (close,params,forecast_steps):
    close_series = close
    # close_series is your Series from CSV with datetime index
    prices = close_series

    # Fit ARIMA model
    model = ARIMA(prices, order=(params[0],params[1],params[2]))
    model_fit = model.fit()

    forecast_result = model_fit.get_forecast(steps=forecast_steps)
    
    forecast = forecast_result.predicted_mean
    conf_int = forecast_result.conf_int().to_numpy()
    return forecast,conf_int

def model_AUTOARIMA(close, forecast_steps):
    close_series = close
    prices = close_series

    # Fit auto_arima model
    model = auto_arima(
        prices,
        seasonal=False,
        stepwise=True,
        suppress_warnings=True,
        trace=False
    )

    # Forecast
    forecast, conf_int = model.predict(
        n_periods=forecast_steps,
        return_conf_int=True
    )
    return forecast, conf_int

def plot_forecast (ax,close, forecast,conf_int,forecast_steps):
    close_series = close
    # Example: close_series is your Series of closing prices indexed by date
    prices = close_series  # numpy array for find_peaks
    
    # Create forecast index: continue from last date
    last_date = prices.index[-1]
    # Preserve frequency if it exists, otherwise assume daily
    freq = prices.index.freq or pd.infer_freq(prices.index) or 'B'  # default to business days
    forecast_index = pd.date_range(start=last_date + pd.Timedelta(days=1), periods=forecast_steps, freq=freq)

    forecast_series = pd.Series(forecast.values, index=forecast_index)
    
    # Forecast
    ax.plot(forecast_series.index, forecast_series, label="Forecast", color='orange')
    
    # Confidence interval
    ax.fill_between(forecast_series.index, 
                     conf_int[:, 0],  # lower
                     conf_int[:, 1],  # upper
                     color='orange', alpha=0.2)
    