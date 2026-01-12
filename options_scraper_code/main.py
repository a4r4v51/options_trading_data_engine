from pathlib import Path
import pandas as pd

from universe import LIQUID_TICKERS
from screener import build_screener
from filters import wheel_filter

# ---------- PATH SETUP ----------
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

all_wheel_candidates = []

for ticker in LIQUID_TICKERS:
    try:
        print(f"Scanning {ticker}...")
        df = build_screener(ticker)
        wheel = wheel_filter(df)

        if not wheel.empty:
            wheel = wheel.copy()
            wheel['ticker'] = ticker
            wheel['mid_price'] = (wheel['bid'] + wheel['ask']) / 2
            wheel['ROC'] = (wheel['mid_price'] / wheel['strike']) * (365 / wheel['DTE'])
            all_wheel_candidates.append(wheel)

    except Exception as e:
        print(f"Skipping {ticker}: {e}")

# ---------- COMBINE & RANK ----------
market_df = pd.concat(all_wheel_candidates, ignore_index=True)

top_100 = (
    market_df
    .sort_values('ROC', ascending=False)
    .head(100)
)

top_100.to_csv(OUTPUT_DIR / "top_100_market_wheel.csv", index=False)

print("\nTOP 10 MARKET WHEEL OPPORTUNITIES:")
print(top_100.head(10))

