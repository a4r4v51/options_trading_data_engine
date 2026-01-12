import yfinance as yf
import pandas as pd
from math import log, sqrt, exp
from scipy.stats import norm


# Black-Scholes Greeks
def black_scholes_greeks(S, K, T, r, sigma, option_type='call'):
    """Calculate Black-Scholes Greeks for a single option."""
    d1 = (log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)

    if option_type == 'call':
        delta = norm.cdf(d1)
        gamma = norm.pdf(d1) / (S * sigma * sqrt(T))
        theta = -(S * norm.pdf(d1) * sigma) / (2 * sqrt(T))
    else:  # put
        delta = -norm.cdf(-d1)
        gamma = norm.pdf(d1) / (S * sigma * sqrt(T))
        theta = -(S * norm.pdf(d1) * sigma) / (2 * sqrt(T))

    vega = S * norm.pdf(d1) * sqrt(T)

    return pd.Series({'delta': delta, 'gamma': gamma, 'theta': theta, 'vega': vega})


def wheel_table(ticker_symbol):
    ticker = yf.Ticker(ticker_symbol)

    # Fetch current price
    hist_price = ticker.history(period="1d")['Close'].iloc[0]

    # Risk-free rate (approximation)
    r = 0.05

    # Fetch options expiration dates (take first one for simplicity)
    exp_dates = ticker.options
    if not exp_dates:
        print(f"No options found for {ticker_symbol}")
        return pd.DataFrame()
    exp = exp_dates[0]

    # Fetch options chains
    opt_chain = ticker.option_chain(exp)
    calls = opt_chain.calls.copy()
    puts = opt_chain.puts.copy()

    # Calculate mid price and time value
    for df in [calls, puts]:
        df['mid_price'] = (df['bid'] + df['ask']) / 2
        df['intrinsic'] = (hist_price - df['strike']).clip(lower=0) if df is calls else (
                    df['strike'] - hist_price).clip(lower=0)
        df['time_value'] = df['mid_price'] - df['intrinsic']
        df['ROC'] = df['time_value'] / hist_price

    # Calculate Greeks
    calls_greeks = calls.apply(
        lambda row: black_scholes_greeks(
            S=hist_price,
            K=row['strike'],
            T=row['lastTradeDate'].to_pydatetime().timestamp() / 31556952 if 'lastTradeDate' in row else 30 / 365,
            # fallback 30 days
            r=r,
            sigma=row['impliedVolatility'] if 'impliedVolatility' in row else 0.3,
            option_type='call'
        ), axis=1
    )

    puts_greeks = puts.apply(
        lambda row: black_scholes_greeks(
            S=hist_price,
            K=row['strike'],
            T=row['lastTradeDate'].to_pydatetime().timestamp() / 31556952 if 'lastTradeDate' in row else 30 / 365,
            r=r,
            sigma=row['impliedVolatility'] if 'impliedVolatility' in row else 0.3,
            option_type='put'
        ), axis=1
    )

    # Add Greeks to the dataframes
    calls = pd.concat([calls, calls_greeks], axis=1)
    puts = pd.concat([puts, puts_greeks], axis=1)

    # Add option type
    calls['option_type'] = 'call'
    puts['option_type'] = 'put'

    # Combine calls and puts
    result = pd.concat([calls, puts], ignore_index=True)

    # Select and reorder columns for readability
    columns_order = [
        'contractSymbol', 'option_type', 'strike', 'bid', 'ask', 'mid_price',
        'intrinsic', 'time_value', 'ROC', 'delta', 'gamma', 'theta', 'vega',
        'impliedVolatility', 'volume', 'openInterest', 'lastPrice'
    ]
    result = result[[col for col in columns_order if col in result.columns]]

    return result


if __name__ == "__main__":
    df = wheel_table("AAPL")  # replace with any ticker
    print(df.head(20))  # show top 20 rows
    df.to_csv("AAPL_wheel_table.csv", index=False)
    print("Wheel table saved to AAPL_wheel_table.csv")
