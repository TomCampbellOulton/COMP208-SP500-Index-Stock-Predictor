import yfinance as yf   # Yahoo Finance
import datetime
import pandas as pd
import pickle   # Save dictionaries to file
START_DATE = "1996-01-02"
END_DATE = "2026-01-14"
TICKERS_FILE = "S&P 500 Historical Components & Changes(01-17-2026).csv"

# Ticker meaning the code for the stock, e.g. ticker for apple is AAPL
def get_stock (ticker, start_date, end_date=""): # ticker being a string, date being a string of format YYYY-MM-DD
    try: # In case the stock hasn't been created / added yet
        start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
        # Check if a date range was provided
        if end_date != "":
            end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
        else:
            end_date = start_date + datetime.timedelta(days=1) # Adds 1 to the start date so yfinance returns the full previous day

        stock_data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=False, progress=False)
        adjusted_stock_data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=True, progress=False)
        # Stock Data format
        # Close = stock["Close"].values[0][0]
        # Open = stock["Open"].values[0][0]
        # High = stock["High"].values[0][0]
        # Low = stock["Low"].values[0][0]
        # Volume = stock["Volume"].values[0][0]
        
        # To improve efficiency
        # First, check the stock actually exists / has values
        if len(stock_data) != 0:
            stock_data_list = []
            for date_time in stock_data.index: # Returns a list of every date
                # Date it returns is datetime, so convert to just date
                date = date_time.date()
                row = stock_data.loc[date_time]
                adjusted_row = adjusted_stock_data.loc[date_time]
                
                close, adj_close = row["High"].iloc[0], adjusted_row["High"].iloc[0]
                high, adj_high = row["Close"].iloc[0], adjusted_row["Close"].iloc[0]
                low, adj_low = row["Low"].iloc[0], adjusted_row["Low"].iloc[0]
                open_val, adj_open_val = row["Open"].iloc[0], adjusted_row["Open"].iloc[0]
                vol, adj_vol = row["Volume"].iloc[0], adjusted_row["Volume"].iloc[0]
                total_value = vol * close
                adj_total_value = adj_vol * adj_close

                
                stock = { "Date":date,
                          "Close": close,
                          "Ajd_Close": adj_close,
                          "High": high,
                          "Ajd_High": adj_high,
                          "Low": low,
                          "Ajd_Low": adj_low,
                          "Open": open_val,
                          "Ajd_Open": adj_open_val,
                          "Volume": vol,
                          "Total Value": total_value}
                stock_data_list.append(stock)
            # Convert to a pandas df
            stock_df = pd.DataFrame(stock_data_list)

            # Store as a csv
            stock_df.to_csv(f'{ticker}_stock_data.csv', index=False)
            
            # Return the stock data
            return stock_df # Only for the date
        else:
            my_error = {"Error":"Failed Download"}
            
            return pd.DataFrame(my_error)
    except ValueError as v_e:
        print(f"Value Error: {v_e}")
    except Exception as e:
        print(f"Exception Error: {e}")
    except:
        input("Your input is required due to an error...")


# Get all dates between start and end
def get_dates_between(start_date, end_date, date_format="%Y-%m-%d"):
    start = datetime.datetime.strptime(start_date, date_format)
    end = datetime.datetime.strptime(end_date, date_format)
    
    delta = end - start
    dates = [(start + datetime.timedelta(days=i)).strftime(date_format) for i in range(delta.days + 1)]
    
    return dates

# Get the tickers from the document
def get_all_tickers(tickers_file):
    tickers_set = set()     # Very efficient for checking presence
    df = pd.read_csv(tickers_file)
    df['tickers'] = df['tickers'].apply(lambda x: x.split(','))

    
    unique = set().union(*df['tickers'])

    return unique

tickers = get_all_tickers(TICKERS_FILE)
dates = get_dates_between(START_DATE, END_DATE)

data = {}
error_tickers = []
# For every ticker
for ticker in tickers:
    new_val = get_stock(ticker, dates[0], dates[-1])
    try:
        if new_val["Error"] == "Failed Download":
            error_tickers.append(ticker)
        else:
            input("An error column exists but the error isn't failed download...")
    except:
        data[ticker] = new_val
print(error_tickers)
with open("stock_data.pkl", "wb") as f:
    pickle.dump(data,f)
with open("error_data.pkl", "wb") as f:
    pickle.dump(error_tickers, f)




















        
