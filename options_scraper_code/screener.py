import yfinance as yf
from data_fetcher import get_option_chain, clean_options_data
from calculations import black_scholes_delta

def build_screener(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    stock_price = ticker.history(period="1d")['Close'].iloc[-1]

    df = get_option_chain(ticker_symbol)
    df = clean_options_data(df)

    df['delta'] = df.apply(
        lambda row: black_scholes_delta(
            stock_price,
            row['strike'],
            row['DTE'] / 365,
            0.05,
            row['IV'],
            row['type']
        ),
        axis=1
    )

    return df
