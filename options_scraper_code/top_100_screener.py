import pandas as pd

# 1️⃣ Load your current options CSV (if you already have it)
all_options = pd.read_csv("output/options.csv")

# 2️⃣ Calculate ROC
# ROC = (option premium / strike price) * (365 / DTE) * 100 to annualize
all_options["ROC"] = ((all_options["last"] / all_options["strike"]) * (365 / all_options["DTE"])) * 100

# 3️⃣ Sort by ROC descending
top_100 = all_options.sort_values(by="ROC", ascending=False).head(100)

# 4️⃣ Save top 100 to CSV
top_100.to_csv("output/top_100_options.csv", index=False)

# 5️⃣ Optional: print top 10 to verify
print(top_100.head(10))
