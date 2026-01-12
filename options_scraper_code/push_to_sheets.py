from google_auth import get_sheets_service
from wheel_table_module import wheel_table
import pandas as pd

# 1️⃣ Your Google Sheet ID and target range
SHEET_ID = "1tFzu89JgKnL-NDzNfI1gUVRpDBRD_ZRh8hbt1HZffX0"  # your sheet ID
RANGE_NAME = "Trade Entry!A1"  # starting cell

# 2️⃣ Choose ticker
ticker = "AAPL"

# 3️⃣ Generate wheel table for ticker
df = wheel_table(ticker)

# 4️⃣ Convert DataFrame to list of lists (Google Sheets format)
values = [df.columns.tolist()] + df.fillna("").values.tolist()

# 5️⃣ Push to Google Sheet
service = get_sheets_service()
body = {"values": values}

result = (
    service.spreadsheets()
    .values()
    .update(
        spreadsheetId="1tFzu89JgKnL-NDzNfI1gUVRpDBRD_ZRh8hbt1HZffX0",
        range="'Wheel Table'!A1",
        valueInputOption="RAW",
        body=body
    )
    .execute()
)

print(f"{result.get('updatedCells')} cells updated in your Google Sheet!")
