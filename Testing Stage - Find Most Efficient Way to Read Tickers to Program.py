
# Get the tickers from the document
@timeit
def get_all_tickers_SPEEEEEED(tickers_file):
    tickers_set = set()     # Very efficient for checking presence
    df = pd.read_csv(tickers_file)
    df['tickers'] = df['tickers'].apply(lambda x: x.split(','))

    
    unique = set().union(*df['tickers'])
    print(len(unique))
# Get the tickers from the document
@timeit
def get_all_tickers_slow(tickers_file):
    # Read the CSV
    df = pd.read_csv(tickers_file)

    # Split the comma-separated tickers into lists
    df['tickers'] = df['tickers'].apply(lambda x: x.split(','))

    # Flatten the list of lists
    all_tickers = []
    for tickers_list in df['tickers']:
        all_tickers.extend(tickers_list)

    # Get unique tickers without using sets
    unique_tickers = []
    for ticker in all_tickers:
        if ticker not in unique_tickers:
            unique_tickers.append(ticker)

    print(f"Total unique tickers: {len(unique_tickers)}")
    return unique_tickers

@timeit
def get_all_tickers_slowest(tickers_file):
    import csv
    unique_tickers = []

    with open(tickers_file, newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            tickers = row['tickers'].split(',')
            for ticker in tickers:
                if ticker not in unique_tickers:
                    unique_tickers.append(ticker)

    print(f"Total unique tickers: {len(unique_tickers)}")
    return unique_tickers

@timeit
def get_all_tickers_slowest_of_all(tickers_file):
    unique_tickers = []

    with open(tickers_file, 'r') as f:
        header = f.readline().strip().split(',')
        tickers_idx = header.index('tickers')

        for line in f:
            line = line.strip()
            columns = []
            current = ""
            in_quotes = False

            # Manual CSV parsing (handles quotes)
            for c in line:
                if c == '"':
                    in_quotes = not in_quotes
                elif c == ',' and not in_quotes:
                    columns.append(current)
                    current = ""
                else:
                    current += c
            columns.append(current)  # add last column

            tickers_str = columns[tickers_idx]
            tickers = [t.strip() for t in tickers_str.split(',')]
            
            for ticker in tickers:
                if ticker not in unique_tickers:  # slow uniqueness
                    unique_tickers.append(ticker)

    print(f"Total unique tickers: {len(unique_tickers)}")
    return unique_tickers

@timeit
def get_unique_tickers_fast(tickers_file):
    import csv
    unique_dict = {}  # keys will be unique tickers

    with open(tickers_file, newline='') as f:
        reader = csv.DictReader(f)  # correctly handles commas inside quotes
        for row in reader:
            tickers_str = row.get('tickers', '')
            if not tickers_str:
                continue
            tickers = [t.strip() for t in tickers_str.split(',')]
            for ticker in tickers:
                unique_dict[ticker] = None  # O(1) insertion

    unique_tickers = list(unique_dict.keys())
    print(f"Total unique tickers: {len(unique_tickers)}")
    return unique_tickers

@timeit
def get_unique_tickers_superfast(tickers_file):
    # Read the CSV into a Polars DataFrame
    df = pl.read_csv(tickers_file, columns=["tickers"])
    
    # Split tickers by comma and explode into a long column
    unique_tickers = (
        df.with_columns(
            pl.col("tickers").str.split(",").alias("tickers_list")
        )
        .explode("tickers_list")  # turns list into rows
        .select("tickers_list")
        .unique()  # ultra fast
        .to_series()
        .to_list()
    )

    print(f"Total unique tickers: {len(unique_tickers)}")
    return unique_tickers

@timeit
def get_unique_tickers_ultrafast(tickers_file):
    # Read only the 'tickers' column (saves memory)
    df = pd.read_csv(tickers_file, usecols=['tickers'], dtype=str)

    # Split each row by comma into lists
    tickers_lists = df['tickers'].str.split(',')

    # Flatten all tickers into a single NumPy array
    all_tickers = np.concatenate(tickers_lists.to_numpy())

    # Get unique tickers using NumPy (fastest)
    unique_tickers = np.unique(all_tickers)

    print(f"Total unique tickers: {len(unique_tickers)}")
    return unique_tickers.tolist()

@timeit
def get_unique_tickers_ultimate(tickers_file):
    # Read only the 'tickers' column
    df = pl.read_csv(tickers_file, columns=["tickers"])
    
    # Split the comma-separated tickers into lists and explode into rows
    unique_tickers = (
        df.with_columns(
            pl.col("tickers").str.split(",").alias("tickers_list")
        )
        .explode("tickers_list")           # turn list into individual rows
        .select("tickers_list")
        .unique()                          # super-fast unique operation
        .to_series()
        .apply(lambda x: x.strip())        # remove extra spaces
        .to_list()
    )

    print(f"Total unique tickers: {len(unique_tickers)}")
    return unique_tickers

