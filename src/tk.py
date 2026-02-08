import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

import matplotlib.pyplot as plt
import sys
import pandas as pd

import forecastmodels as fm
import tradesignals as ts
import indicatorplots as ip
import datahandler as dh

global df 

def update_plot_event(event, ax1, ax2, ax3, canvas, console):
    global df;
    user_input = console.get("end-1c linestart", "end-1c").strip()
    args = user_input.split()
    console.delete("1.0", tk.END)
    try:
        command = args[0].strip()
    except IndexError:
        command = 'null'
        
    if command=='LOAD':
        ticker = args[1].strip()
        if args[2] == 'csv':
            fromcsv = True
        else:
            fromcsv = False
            
        csvname = f"../data/{ticker}_OHLC.csv"
            
        if not fromcsv:
            dh.pull_OHLC (ticker,"5y","1d")
            
        df = dh.csv_OHLC (csvname)
        close = df["Close"]
        
        ax1.clear()
        ax2.clear()
        ax3.clear()
        ip.plot_close (ax1,close)
        ip.plot_RSI (ax2,close)
        ip.plot_ATR (ax3,df)
        
    elif command=='CLEAR':
        ax1.clear()
        ax2.clear()
        ax3.clear()
        df = pd.DataFrame()
        
    elif command=='SHOW':
        label = args[1]
        close = df["Close"]
        if label=="MA":
            ip.plot_MA50(ax1,close)
            ip.plot_MA200(ax1,close)
        elif label=="BOL":
            ip.plot_STD(ax1,close,2,20)
        elif label=="TIC":
            df_signals = ts.generate_trading_signals(df)
            ts.plot_signals (ax1,df_signals)
        else:
             console.insert("end", f"\nMA - Moving Average\n")
             console.insert("end", f"BOL - Bollinger Bands\n")
             console.insert("end", f"TIC - Trend Signals\n")
                
    elif command=='FORECAST':
        forecast_steps=200
        close = df["Close"]
        forecast,conf_int = fm.model_ARIMA (close,[60,1,0],forecast_steps)
        fm.plot_forecast (ax1,close,forecast,conf_int,forecast_steps)
        
    elif command=='RM':
        label = args[1]
        if label=="TIC":
            ip.plot_remove(ax1,"Buy Zone")
            ip.plot_remove(ax1,"Sell Zone")
            ip.plot_remove(ax1,"Trend Buy")
            ip.plot_remove(ax1,"Trend Sell")
        else:
            ip.plot_remove(ax1,label)
        
    elif command=='HELP':
        console.insert("end", f"\nTRENDTICK command list\n")
        console.insert("end", f"LOAD ticker csv/api\n")
        console.insert("end", f"SHOW label\n")
        console.insert("end", f"RM label\n")
        console.insert("end", f"CLEAR\n")
        console.insert("end", f"HELP\n")
        console.insert("end", f"EXIT\n")
        
    elif command=='EXIT':
        sys.exit()
        
    else:
        console.insert("end", f"\nUnknown command. HELP to list commands.\n")

    ax1.legend(fontsize=6)
    canvas.draw()
    return "break"

def main():
    # Redirects all standard error output to a file
    # sys.stderr = open('error.log', 'w')
    df = pd.DataFrame()
    
    root = tk.Tk()
    root.grid_rowconfigure(0, weight=0) # nav window small
    root.grid_rowconfigure(1, weight=1) # Plot row expands
    root.grid_rowconfigure(2, weight=0) # Console row stays small
    root.grid_columnconfigure(0, weight=1)
    
    # Plot (Top)
    fig, (ax_main, ax_sub1,ax_sub2) = plt.subplots(3, 1, sharex=True, figsize=(12,6), gridspec_kw={'height_ratios': [4, 1,1]})
    
    canvas = FigureCanvasTkAgg(fig, master=root)
    
    # Add Navigation Toolbar
    toolbar_frame = tk.Frame(root)
    toolbar_frame.grid(row=0, column=0, sticky="ew")
    toolbar = NavigationToolbar2Tk(canvas, toolbar_frame)
    toolbar.update()

    canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew")
    
    # Console (Bottom)
    
    #console = tk.Text(root, height=5)
    console = ScrolledText(
            root,
            height=5,
            bg="black",
            fg="lime",
            insertbackground="white"
        )
    console.grid(row=2, column=0, sticky="ew")
    console.bind("<Return>", lambda event: update_plot_event(event, ax_main, ax_sub1, ax_sub2, canvas, console))
    root.mainloop()
    
if __name__ == "__main__":
    main()