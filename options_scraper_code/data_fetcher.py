import yfinance as yf
import pandas as pd
from datetime import datetime

def get_option_chain(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)
    expirations = ticker.options
    all_options = []

    for exp in expirations:
        chain = ticker.option_chain(exp)

        for opt_type, df in [('call', chain.calls), ('put', chain.puts)]:
            df = df.copy()
            df['type'] = opt_type
            df['expiration'] = exp
            all_options.append(df)

    return pd.concat(all_options, ignore_index=True)


def clean_options_data(df):
    today = datetime.utcnow()
    df['expiration'] = pd.to_datetime(df['expiration'])
    df['DTE'] = (df['expiration'] - today).dt.days

    return df.rename(columns={
        'contractSymbol': 'contract',
        'impliedVolatility': 'IV',
        'openInterest': 'OI'
    })[[
        'contract', 'type', 'strike', 'bid', 'ask',
        'lastPrice', 'IV', 'volume', 'OI',
        'expiration', 'DTE'
    ]]
