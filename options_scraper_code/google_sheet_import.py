from google_auth import get_sheets_service

# The ID of your Google Sheet (from the URL)
SHEET_ID = "1tFzu89JgKnL-NDzNfI1gUVRpDBRD_ZRh8hbt1HZffX0"

# Column C has tickers (1-indexed, so C is 3)
RANGE_NAME = "Trade Entry!C:C"  # change Sheet1 if your sheet name is different

def get_tickers():
    sheet = get_sheets_service().spreadsheets()
    result = sheet.values().get(spreadsheetId=SHEET_ID, range=RANGE_NAME).execute()
    tickers_raw = result.get("values", [])
    # Skip header
    tickers = [row[0] for row in tickers_raw[1:] if row]
    return tickers


if __name__ == "__main__":
    tickers = get_tickers()
    print("Tickers found:", tickers)
