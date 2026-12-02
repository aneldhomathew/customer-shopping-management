
import sqlite3
import pandas as pd

# Establish database connectivity
conn = sqlite3.connect("shopping_db.db")
cursor = conn.cursor()

# Create customer shopping table
cursor.execute("""
CREATE TABLE IF NOT EXISTS customer_shopping (
    customer_id INTEGER PRIMARY KEY,
    age INTEGER,
    gender TEXT,
    item_purchased TEXT,
    category TEXT,
    purchase_amount REAL,
    location TEXT,
    season TEXT,
    review_rating REAL,
    payment_method TEXT,
    previous_purchases INTEGER,
    frequency TEXT
)
""")

# Read the Kaggle dataset
df = pd.read_csv("shopping_trends.csv")

# Select the required columns
df = df[[
    "Customer ID",
    "Age",
    "Gender",
    "Item Purchased",
    "Category",
    "Purchase Amount (USD)",
    "Location",
    "Season",
    "Review Rating",
    "Payment Method",
    "Previous Purchases",
    "Frequency of Purchases"
]]

# Insert dataset records using parameterized query
cursor.executemany("""
INSERT OR IGNORE INTO customer_shopping
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", list(df.itertuples(index=False, name=None)))

# Save changes
conn.commit()

# Count total records
cursor.execute("SELECT COUNT(*) FROM customer_shopping")
count = cursor.fetchone()[0]

print("Database connected successfully!")
print("Table created successfully!")
print("Dataset imported successfully!")
print("Total records:", count)

# Display first five records
cursor.execute("SELECT * FROM customer_shopping LIMIT 5")

print("\nFirst five customer records:")
for row in cursor.fetchall():
    print(row)

# Close database connection
cursor.close()
conn.close()

print("\nDatabase connection closed.")
