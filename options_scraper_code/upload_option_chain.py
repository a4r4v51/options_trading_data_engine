from google_auth import get_sheets_service
from wheel_table_module import wheel_table, prepare_horizontal_table  # your existing functions
import pandas as pd

# Google Sheet ID
SHEET_ID = "1tFzu89JgKnL-NDzNfI1gUVRpDBRD_ZRh8hbt1HZffX0"

def get_tickers():
    """Pull tickers from column C of the Trade Entry sheet."""
    sheet = get_sheets_service().spreadsheets()
    result = sheet.values().get(spreadsheetId=SHEET_ID, range="Trade Entry!C:C").execute()
    tickers_raw = result.get("values", [])
    tickers = [row[0] for row in tickers_raw[1:] if row]  # skip header
    return tickers

def upload_to_sheet(df, sheet_name):
    """Upload DataFrame to a specific sheet/tab in Google Sheets."""
    service = get_sheets_service()
    sheet = service.spreadsheets()
    data = [df.columns.tolist()] + df.values.tolist()  # include header
    sheet.values().update(
        spreadsheetId=SHEET_ID,
        range=f"'{sheet_name}'!A1",
        valueInputOption="RAW",
        body={"values": data}
    ).execute()
    print(f"Uploaded {sheet_name} successfully!")

if __name__ == "__main__":
    tickers = get_tickers()
    print("Tickers found:", tickers)

    for ticker in tickers:
        try:
            print(f"\nProcessing {ticker}...")
            df = wheel_table(ticker)  # generate wheel table
            df_horizontal = prepare_horizontal_table(df)  # convert to horizontal

            # Optional: name sheet tab after ticker
            sheet_name = ticker.upper()
            upload_to_sheet(df_horizontal, sheet_name)
        except Exception as e:
            print(f"Error processing {ticker}: {e}")
