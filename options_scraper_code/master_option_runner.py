import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from google_auth import get_sheets_service

# -------------------------------
# Google Sheets config
# -------------------------------
SHEET_ID = "1MpygJ9-IKrSbKPL4Szk46C5eL7mKarWUppr4YOH5cI4"
TICKER_RANGE = "Lookups!A:A"
OUTPUT_RANGE = "OptionData!A1"

# -------------------------------
# Black-Scholes Greeks functions
# -------------------------------
from math import log, sqrt, exp
from scipy.stats import norm

def black_scholes_greeks(S, K, T, r, sigma, option_type):
    if T == 0 or sigma == 0:
        # If expiration today or volatility 0, Greeks collapse
        return 0, 0, 0, 0
    d1 = (log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * sqrt(T))
    d2 = d1 - sigma * sqrt(T)
    if option_type.lower() == "call":
        delta = norm.cdf(d1)
        gamma = norm.pdf(d1) / (S * sigma * sqrt(T))
        theta = (-S * norm.pdf(d1) * sigma / (2 * sqrt(T))) - r * K * exp(-r * T) * norm.cdf(d2)
    elif option_type.lower() == "put":
        delta = -norm.cdf(-d1)
        gamma = norm.pdf(d1) / (S * sigma * sqrt(T))
        theta = (-S * norm.pdf(d1) * sigma / (2 * sqrt(T))) + r * K * exp(-r * T) * norm.cdf(-d2)
    else:
        delta = gamma = theta = 0
    return delta, gamma, theta, sigma

# -------------------------------
# Fetch tickers from Google Sheet
# -------------------------------
def get_tickers():
    sheet = get_sheets_service().spreadsheets()
    result = sheet.values().get(spreadsheetId=SHEET_ID, range=TICKER_RANGE).execute()
    tickers_raw = result.get("values", [])
    tickers = [row[0] for row in tickers_raw[1:] if row]  # skip header
    return tickers

# -------------------------------
# Build database table for each ticker
# -------------------------------
def build_database_table(ticker):
    try:
        stock = yf.Ticker(ticker)
        price = stock.history(period="1d")["Close"].iloc[-1]
        expirations = stock.options[:7]  # first 7 expirations (~50 days)
    except Exception as e:
        print(f"Error fetching {ticker}: {e}")
        return pd.DataFrame()  # empty df if failed

    all_rows = []
    for exp in expirations:
        try:
            opt_chain = stock.option_chain(exp)
        except Exception as e:
            print(f"Error fetching options {ticker} {exp}: {e}")
            continue

        for side, df in zip(["call", "put"], [opt_chain.calls, opt_chain.puts]):
            if df.empty:
                continue
            # Sort by strike price and pick 10 lower + 10 higher around current price
            df["diff"] = abs(df["strike"] - price)
            df = df.nsmallest(20, "diff")  # 20 strikes around current price

            for _, row in df.iterrows():
                # Handle missing fields safely
                ask = row.get("ask", 0) or 0
                bid = row.get("bid", 0) or 0
                mid = (ask + bid)/2 if ask and bid else 0
                vol = row.get("volume", 0) or 0
                oi = row.get("openInterest", 0) or 0
                K = row.get("strike", 0)
                intrinsic = max(0, price - K) if side == "call" else max(0, K - price)
                time_to_exp = (datetime.strptime(exp, "%Y-%m-%d") - datetime.now()).days / 365
                sigma = row.get("impliedVolatility", 0.3)  # default 30% if missing
                delta, gamma, theta, iv = black_scholes_greeks(price, K, time_to_exp, 0.01, sigma, side)

                all_rows.append({
                    "Ticker": ticker,
                    "Expiration": exp,
                    "Event/Side": side,
                    "Strike Price": K,
                    "Ask": ask,
                    "Bid": bid,
                    "Mid": mid,
                    "Volume": vol,
                    "Open Interest": oi,
                    "Intrinsic Value": intrinsic,
                    "Time Value": max(0, mid - intrinsic),
                    "Implied Volatility": iv,
                    "Delta": delta,
                    "Gamma": gamma,
                    "Theta": theta
                })
    if all_rows:
        return pd.DataFrame(all_rows)
    return pd.DataFrame()

# -------------------------------
# Write full database to Google Sheet
# -------------------------------
def write_to_sheet(df):
    sheet = get_sheets_service().spreadsheets()
    df_clean = df.fillna("").astype(str)  # sanitize NaNs for Sheets
    values = [df_clean.columns.tolist()] + df_clean.values.tolist()
    sheet.values().update(
        spreadsheetId=SHEET_ID,
        range=OUTPUT_RANGE,
        valueInputOption="RAW",
        body={"values": values}
    ).execute()

# -------------------------------
# Main runner
# -------------------------------
def main():
    tickers = get_tickers()
    print("Tickers found:", tickers)

    all_data = []
    for t in tickers:
        print(f"Processing {t}...")
        try:
            df = build_database_table(t)
            if not df.empty:
                all_data.append(df)
        except Exception as e:
            print(f"Error processing {t}: {e}")

    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)
        write_to_sheet(final_df)
        print("All data written successfully!")
    else:
        print("No data to write.")

if __name__ == "__main__":
    main()
