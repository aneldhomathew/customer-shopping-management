
import mysql.connector
import pandas as pd
from pathlib import Path
from getpass import getpass

# Establish database connectivity
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass("Enter MySQL password: "),
    port=3306
)

cursor = conn.cursor()

try:
    print("MySQL connected successfully!")

    # Create database
    cursor.execute("CREATE DATABASE IF NOT EXISTS shopping_db")
    cursor.execute("USE shopping_db")

    print("Database created successfully!")

    # Create table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_shopping (
            customer_id INT PRIMARY KEY,
            age INT,
            gender VARCHAR(20),
            item_purchased VARCHAR(100),
            category VARCHAR(50),
            purchase_amount DECIMAL(10,2),
            location VARCHAR(100),
            season VARCHAR(20),
            review_rating FLOAT,
            payment_method VARCHAR(50),
            previous_purchases INT,
            frequency VARCHAR(50)
        )
    """)

    print("Table created successfully!")

    # Read dataset
    csv_path = Path(__file__).with_name("shopping_trends.csv")
    df = pd.read_csv(csv_path)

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

    # Insert records using parameterized query
    cursor.executemany("""
        INSERT IGNORE INTO customer_shopping
        VALUES (%s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s)
    """, list(df.itertuples(index=False, name=None)))

    conn.commit()

    print("Dataset imported successfully!")

    # Count records
    cursor.execute("SELECT COUNT(*) FROM customer_shopping")
    print("Total records:", cursor.fetchone()[0])

    # Display first five records
    cursor.execute("""
        SELECT * FROM customer_shopping
        ORDER BY customer_id LIMIT 5
    """)

    print("\nFirst five customer records:")

    for row in cursor.fetchall():
        print(row)

except (mysql.connector.Error, ValueError, OSError) as e:
    conn.rollback()
    print("Error:", e)

finally:
    cursor.close()
    conn.close()
    print("\nDatabase connection closed.")
