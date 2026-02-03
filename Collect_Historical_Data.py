# CODE FROM Farrell Aultman - https://github.com/fja05680/sp500

from datetime import datetime
import os
import pandas as pd

pd.options.mode.chained_assignment = None  # default='warn'
pd.set_option('display.max_rows', 600)

def get_table(filename):

    if os.path.isfile(filename):
        df = pd.read_csv(filename, index_col='date')
        return df
    else:
        print("No file")

filename = 'S&P 500 Historical Components & Changes.csv'
df = get_table(filename)

# Convert ticker column from csv to list, then sort.
df['tickers'] = df['tickers'].apply(lambda x: sorted(x.split(',')))

# Replace SYMBOL-yyyymm with SYMBOL.
df['tickers'] = [[ticker.split('-')[0] for ticker in tickers] for tickers in df['tickers']]

df.loc[df.index > '2018-10-31', 'tickers'].apply(lambda x: x.append('LIN'))


df['tickers'] = [sorted(list(set(tickers))) for tickers in df['tickers']]

l = list(df['tickers'].head(3100))[1500]

# Read S&P 500 changes csv file.
filename = 'sp500_changes_since_2019.csv'
changes = get_table(filename)

# Convert ticker column from csv to list, then sort
changes['add'] = changes['add'].apply(lambda x: sorted(x.split(',')) if pd.notna(x) and x else [])
changes['remove'] = changes['remove'].apply(lambda x: sorted(x.split(',')) if pd.notna(x) and x else [])

# Copy the last row in dataframe, modify for changes, then append.
for change in changes.itertuples():

    new_row = df.tail(1)
    
    tickers = list(new_row['tickers'].iloc[0])
    tickers += change.add
    tickers = list(set(tickers) - set(change.remove))
    tickers = sorted(tickers)
    
    d = {'date':change.Index, 'tickers':[tickers]}
    new_entry = pd.DataFrame(d)
    new_entry.set_index('date', inplace=True)
    df = pd.concat([df, new_entry])

# compare last row to current S&P500 list
filename = 'sp500.csv'
current = pd.read_csv(filename)
current = list(current['Symbol'])
last_entry = list(df['tickers'].iloc[-1])

diff = list(set(current) - set(last_entry)) + list(set(last_entry) - set(current))

# Convert tickers column back to csv.
df['tickers'] = df['tickers'].apply(lambda x: ",".join(x))

now = datetime.now()
dt_string = now.strftime('%m-%d-%Y') # mm-dd-YYYY
filename = 'S&P 500 Historical Components & Changes({}).csv'.format(dt_string)
df.to_csv(filename)
