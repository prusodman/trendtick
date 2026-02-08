import matplotlib.pyplot as plt
from scipy.signal import find_peaks
import sys

import forecastmodels as fm
import tradesignals as ts
import indicatorplots as ip
import datahandler as dh

##### SETS UP STANDARD LAYOUT #####
def standard_layout (df,close,fig,ax_main,ax_sub1,ax_sub2,forecast_steps=200):

    ip.plot_close (ax_main,close)
    ip.plot_MA50 (ax_main,close)
    ip.plot_MA200 (ax_main,close)
    #plot_remove(plt,"MA50")
    ip.plot_STD(ax_main,close,2,20)
    #plot_MINMAX (ax_main,close,10)
    
    forecast,conf_int = fm.model_ARIMA (close,[60,1,0],forecast_steps)
    #forecast,conf_int = model_AUTOARIMA (close,forecast_steps)
    fm.plot_forecast (ax_main,close,forecast,conf_int,forecast_steps)
    
    ip.plot_RSI (ax_sub1,close)
    ip.plot_ATR (ax_sub2,df)
    
    df_signals = ts.generate_trading_signals(df)
    #print(df_signals[["Close","SMA50","SMA200","BB_upper","BB_lower","RSI14","ATR14","Signal"]].tail(10))
    ts.plot_signals (ax_main,df_signals)
    
    show_plot(fig,ax_main,ax_sub1,ax_sub2,False,False)

##### PLOT RENDER AND FORMAT #####
def show_plot(fig,ax_main,ax_sub1,ax_sub2,dark=False,ylog=False):

    if dark:
        # Set black background for figure and axes
        fig.patch.set_facecolor('black')      # figure background

        # --------------------------
        # Make all text, ticks, labels, spines white
        # --------------------------
        for ax in [ax_main,ax_sub1,ax_sub2]:
            ax.set_facecolor('black')
            # Tick labels
            ax.tick_params(colors='white', labelsize=10)

            # Axis labels
            ax.xaxis.label.set_color('white')
            ax.yaxis.label.set_color('white')

            # Spines
            for spine in ax.spines.values():
                spine.set_color('white')

            # Grid
            ax.grid(color='gray', linestyle='--', alpha=0.3)

            # Legend text
            legend = ax.get_legend()
            if legend:
                for text in legend.get_texts():
                    text.set_color('white')
    if ylog:
        fig.ax_main.set_yscale('log')
    
    ax_main.grid(True)
    ax_main.legend()
    plt.subplots_adjust(hspace=0)
    plt.show()
            
##### MAIN #####
def main():
    
    # Redirects all standard error output to a file
    sys.stderr = open('error.log', 'w')
    
    print ("From csv?")
    fromcsv = input ();
    
    print ("Enter ticker:")
    ticker = input ();
    
    csvname = f"../data/{ticker}_OHLC.csv"
    
    if not fromcsv:
        dh.pull_OHLC (ticker,"5y","1d")
        
    df = dh.csv_OHLC (csvname)
    
    fig, (ax_main, ax_sub1,ax_sub2) = plt.subplots(3, 1, sharex=True, figsize=(12,6), gridspec_kw={'height_ratios': [4, 1,1]})
    close = df["Close"]
    
    standard_layout(df,close,fig,ax_main,ax_sub1,ax_sub2)

if __name__ == "__main__":
    main()