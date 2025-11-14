from pymongo import MongoClient
import pandas as pd
import os

# 1️⃣ Connect to MongoDB
client = MongoClient("mongodb+srv://vinaydraj14:vinay1382@cluster0.uw8zzok.mongodb.net/expense_db?retryWrites=true&w=majority&appName=Cluster0")  # adjust if needed
db = client["expense_db"]  # replace with your actual MongoDB database name
transactions = db["transactions"]

# 2️⃣ Fetch only corrected transactions
cursor = transactions.find({
    "correctedCategory": {"$exists": True, "$ne": None, "$ne": ""}
})

records = list(cursor)

if not records:
    print("⚠️ No corrected transactions found.")
    exit()

# 3️⃣ Convert to DataFrame
data = []
for t in records:
    merchant = t.get("merchantName", "")
    desc = ""

    # optional: combine item names if available
    if "items" in t and t["items"]:
        desc = " ".join([i.get("name", "") for i in t["items"]])

    cat = t.get("correctedCategory", "")
    if merchant and cat:
        data.append({
            "merchant": merchant,
            "description": desc,
            "category": cat
        })

df_new = pd.DataFrame(data)
print(f"✅ Extracted {len(df_new)} corrected samples from MongoDB")

# 4️⃣ Load existing training data
train_file = "training_data.csv"

if os.path.exists(train_file):
    df_old = pd.read_csv(train_file)
    print(f"📂 Existing training samples: {len(df_old)}")
    # Combine both, remove duplicates
    df_combined = pd.concat([df_old, df_new]).drop_duplicates(subset=["merchant", "description"], keep="last")
else:
    print("⚠️ training_data.csv not found, creating new one.")
    df_combined = df_new

# 5️⃣ Save back to CSV
df_combined.to_csv(train_file, index=False)
print(f"✅ Updated training data saved → {train_file}")
