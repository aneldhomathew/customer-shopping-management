
import mysql.connector
import pandas as pd
from getpass import getpass

# Establish database connectivity
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass("Enter MySQL password: "),
    database="shopping_db",
    port=3306
)

cursor = conn.cursor(buffered=True)

print("MySQL connected successfully!")


# Display records in table format
def display_records(query, params=()):
    cursor.execute(query, params)
    records = cursor.fetchall()

    if not records:
        print("No records found!")
    else:
        df = pd.DataFrame(
            records,
            columns=cursor.column_names
        )

        print(df.to_string(index=False))
        print("\nTotal records:", len(df))


# CREATE - Insert new customer record
def insert_record():
    print("\n--- INSERT CUSTOMER RECORD ---")

    customer_id = int(input("Enter Customer ID: "))
    age = int(input("Enter Age: "))
    gender = input("Enter Gender: ")
    item = input("Enter Item Purchased: ")
    category = input("Enter Category: ")
    amount = float(input("Enter Purchase Amount (USD): "))
    location = input("Enter Location: ")
    season = input("Enter Season: ")
    rating = float(input("Enter Review Rating: "))
    payment = input("Enter Payment Method: ")
    previous = int(input("Enter Previous Purchases: "))
    frequency = input("Enter Purchase Frequency: ")

    cursor.execute("""
        INSERT INTO customer_shopping
        VALUES (%s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s)
    """, (customer_id, age, gender, item, category,
          amount, location, season, rating, payment,
          previous, frequency))

    conn.commit()
    print("Customer record inserted successfully!")


# READ - Display all records
def view_records():
    print("\n--- ALL CUSTOMER RECORDS ---")

    display_records("""
        SELECT * FROM customer_shopping
        ORDER BY customer_id
    """)


# READ - Search by product category
def search_category():
    category = input("Enter Product Category: ")

    display_records("""
        SELECT * FROM customer_shopping
        WHERE LOWER(category) = LOWER(%s)
    """, (category,))


# READ - Search by purchase amount
def search_amount():
    amount = float(input("Enter Minimum Purchase Amount: "))

    display_records("""
        SELECT * FROM customer_shopping
        WHERE purchase_amount >= %s
    """, (amount,))


# READ - Search by Customer ID
def search_customer():
    customer_id = int(input("Enter Customer ID: "))

    display_records("""
        SELECT * FROM customer_shopping
        WHERE customer_id = %s
    """, (customer_id,))


# UPDATE - Modify existing customer record
def update_record():
    customer_id = int(input("Enter Customer ID to Update: "))

    cursor.execute("""
        SELECT * FROM customer_shopping
        WHERE customer_id = %s
    """, (customer_id,))

    if cursor.fetchone() is None:
        print("Customer ID not found!")
        return

    print("\nExisting customer details:")

    display_records("""
        SELECT * FROM customer_shopping
        WHERE customer_id = %s
    """, (customer_id,))

    item = input("Enter New Item Purchased: ")
    category = input("Enter New Category: ")
    amount = float(input("Enter New Purchase Amount: "))

    cursor.execute("""
        UPDATE customer_shopping
        SET item_purchased = %s,
            category = %s,
            purchase_amount = %s
        WHERE customer_id = %s
    """, (item, category, amount, customer_id))

    conn.commit()
    print("Customer record updated successfully!")


# DELETE - Remove customer record
def delete_record():
    customer_id = int(input("Enter Customer ID to Delete: "))

    cursor.execute("""
        SELECT * FROM customer_shopping
        WHERE customer_id = %s
    """, (customer_id,))

    if cursor.fetchone() is None:
        print("Customer ID not found!")
        return

    confirm = input("Confirm deletion (y/n): ")

    if confirm.strip().lower() in ("yes", "y"):
        cursor.execute("""
            DELETE FROM customer_shopping
            WHERE customer_id = %s
        """, (customer_id,))

        conn.commit()
        print("Customer record deleted successfully!")

    else:
        print("Deletion cancelled.")


# Main menu
try:
    while True:
        print("\n" + "=" * 50)
        print("   CUSTOMER SHOPPING MANAGEMENT SYSTEM")
        print("              MySQL DATABASE")
        print("=" * 50)

        print("1. Insert Customer Record")
        print("2. Display All Customer Records")
        print("3. Search by Product Category")
        print("4. Search by Purchase Amount")
        print("5. Search by Customer ID")
        print("6. Update Customer Record")
        print("7. Delete Customer Record")
        print("8. Exit")

        print("=" * 50)

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                insert_record()

            elif choice == "2":
                view_records()

            elif choice == "3":
                search_category()

            elif choice == "4":
                search_amount()

            elif choice == "5":
                search_customer()

            elif choice == "6":
                update_record()

            elif choice == "7":
                delete_record()

            elif choice == "8":
                print("Thank you!")
                break

            else:
                print("Invalid choice! Try again.")

        except (mysql.connector.Error, ValueError) as e:
            conn.rollback()
            print("Error:", e)

finally:
    cursor.close()
    conn.close()
    print("MySQL database connection closed.")
