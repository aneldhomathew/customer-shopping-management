
import streamlit as st
import sqlite3
import mysql.connector
import pandas as pd
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Customer Shopping Management",
    page_icon=":material/shopping_bag:",
    layout="wide"
)

# Dashboard styling
st.markdown("""
<style>

.stApp {
    background-color: #212121;
    color: #eeeeee;
}

[data-testid="stSidebar"] {
    background-color: #111111;
    border-right: 1px solid #333333;
}

[data-testid="stSidebar"] * {
    color: #eeeeee;
}

[data-testid="stHeader"] {
    background-color: #212121;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

h1, h2, h3 {
    color: #eeeeee !important;
}

[data-testid="stWidgetLabel"] p {
    color: #cccccc;
    font-size: 16px;
    font-weight: 600;
}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    background-color: #212121 !important;
    color: #eeeeee !important;
    border-radius: 25px !important;
    padding-left: 18px;
}

[data-baseweb="input"] {
    background-color: #212121 !important;
    border: 1px solid #555555 !important;
    border-radius: 25px !important;
}

[data-baseweb="select"] > div {
    background-color: #212121 !important;
    border: 1px solid #555555 !important;
    border-radius: 25px !important;
    color: #eeeeee !important;
}

[data-testid="stNumberInput"] button {
    display: none !important;
}

[data-testid="stNumberInputStepUp"],
[data-testid="stNumberInputStepDown"] {
    display: none !important;
}

[data-testid="stForm"] {
    border: none;
    padding: 0;
}

.stButton button,
.stFormSubmitButton button {
    background-color: #303030 !important;
    color: #eeeeee !important;
    border: 1px solid #444444 !important;
    border-radius: 25px !important;
    width: 100%;
    min-height: 45px;
    font-weight: 600;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background-color: #454545 !important;
    border-color: #888888 !important;
}

[data-testid="stRadio"] label {
    padding: 5px 0;
}

</style>
""", unsafe_allow_html=True)

# Dashboard heading
st.title(":material/shopping_bag: Customer Shopping Management System")

st.caption(
    "Customer Shopping Behavior and Retail Purchase Analytics"
)

# Sidebar database selection
st.sidebar.header(":material/database: Select Database")

database = st.sidebar.selectbox(
    "Database",
    ["SQLite", "MySQL"],
    label_visibility="collapsed"
)

password = ""

if database == "MySQL":
    password = st.sidebar.text_input(
        "MySQL Password",
        type="password"
    )

st.sidebar.divider()

# Sidebar navigation
st.sidebar.header(":material/menu: Select Operation")

choice = st.sidebar.radio(
    "Operation",
    ["Create", "Read", "Update", "Delete"],
    label_visibility="collapsed"
)

# Database connectivity
def connect_db():

    if database == "SQLite":

        db_path = Path(__file__).with_name("shopping_db.db")

        if not db_path.exists():
            raise FileNotFoundError("SQLite database not found!")

        return sqlite3.connect(db_path)

    else:

        return mysql.connector.connect(
            host="localhost",
            user="root",
            password=password,
            database="shopping_db",
            port=3306
        )


# Execute SQL queries
def execute_query(query, params=(), read=False):

    conn = connect_db()
    cursor = None

    try:

        cursor = conn.cursor()

        if database == "MySQL":
            query = query.replace("?", "%s")

        cursor.execute(query, params)

        if read:

            records = cursor.fetchall()
            columns = [col[0] for col in cursor.description]

            return pd.DataFrame(records, columns=columns)

        conn.commit()

        return cursor.rowcount

    except Exception:

        conn.rollback()
        raise

    finally:

        if cursor is not None:
            cursor.close()

        conn.close()


# Insert customer record
def insert_record(values):

    return execute_query("""
        INSERT INTO customer_shopping
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, values)


# Display all customer records
def view_records():

    return execute_query("""
        SELECT * FROM customer_shopping
        ORDER BY customer_id
    """, read=True)


# Search by category
def search_category(category):

    return execute_query("""
        SELECT * FROM customer_shopping
        WHERE LOWER(category) = LOWER(?)
    """, (category,), read=True)


# Search by purchase amount
def search_amount(amount):

    return execute_query("""
        SELECT * FROM customer_shopping
        WHERE purchase_amount >= ?
    """, (amount,), read=True)


# Search by customer ID
def search_customer(customer_id):

    return execute_query("""
        SELECT * FROM customer_shopping
        WHERE customer_id = ?
    """, (customer_id,), read=True)


# Update customer record
def update_record(customer_id, item, category, amount):

    return execute_query("""
        UPDATE customer_shopping
        SET item_purchased = ?,
            category = ?,
            purchase_amount = ?
        WHERE customer_id = ?
    """, (item, category, amount, customer_id))


# Delete customer record
def delete_record(customer_id):

    return execute_query("""
        DELETE FROM customer_shopping
        WHERE customer_id = ?
    """, (customer_id,))


# Display records in table format
def display_records(df):

    if df.empty:

        st.warning(
            "No records found!",
            icon=":material/warning:"
        )

    else:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.write("Total Records:", len(df))


# Product categories
categories = [
    "Clothing",
    "Accessories",
    "Footwear",
    "Outerwear"
]

# Check database connection
try:

    execute_query(
        "SELECT COUNT(*) FROM customer_shopping",
        read=True
    )

    st.sidebar.success(
        "Database Connected",
        icon=":material/check_circle:"
    )

    # Create operation
    if choice == "Create":

        st.header(":material/person_add: Add New Customer Record")

        with st.form("insert_form"):

            col1, col2 = st.columns(2)

            with col1:

                customer_id = st.number_input(
                    "Customer ID",
                    min_value=1,
                    value=4001,
                    step=1,
                    format="%d"
                )

                age = st.number_input(
                    "Age",
                    min_value=1,
                    max_value=120,
                    value=25,
                    step=1,
                    format="%d"
                )

                gender = st.selectbox(
                    "Gender",
                    ["Male", "Female"],
                    index=1
                )

                item = st.text_input(
                    "Item Purchased",
                    placeholder="Enter item purchased"
                )

                category = st.selectbox(
                    "Category",
                    categories
                )

                amount = st.number_input(
                    "Purchase Amount (USD)",
                    min_value=0.0,
                    value=0.0,
                    format="%.2f"
                )

            with col2:

                location = st.text_input(
                    "Location",
                    placeholder="Enter location"
                )

                season = st.selectbox(
                    "Season",
                    ["Summer", "Winter", "Spring", "Fall"]
                )

                rating = st.number_input(
                    "Review Rating",
                    min_value=1.0,
                    max_value=5.0,
                    value=4.5,
                    step=0.1,
                    format="%.1f"
                )

                payment = st.selectbox(
                    "Payment Method",
                    [
                        "Cash",
                        "Credit Card",
                        "Debit Card",
                        "PayPal",
                        "Venmo",
                        "Bank Transfer"
                    ]
                )

                previous = st.number_input(
                    "Previous Purchases",
                    min_value=0,
                    value=0,
                    step=1,
                    format="%d"
                )

                frequency = st.selectbox(
                    "Purchase Frequency",
                    [
                        "Weekly",
                        "Bi-Weekly",
                        "Fortnightly",
                        "Monthly",
                        "Every 3 Months",
                        "Quarterly",
                        "Annually"
                    ]
                )

            submit = st.form_submit_button(
                "Insert Record",
                use_container_width=True,
                icon=":material/save:"
            )

            if submit:

                if not item.strip() or not location.strip():

                    st.warning(
                        "Please fill all required fields!",
                        icon=":material/warning:"
                    )

                elif not search_customer(customer_id).empty:

                    st.error(
                        "Customer ID already exists!",
                        icon=":material/error:"
                    )

                else:

                    insert_record((
                        customer_id,
                        age,
                        gender,
                        item.strip(),
                        category,
                        amount,
                        location.strip(),
                        season,
                        rating,
                        payment,
                        previous,
                        frequency
                    ))

                    st.success(
                        "Customer record inserted successfully!",
                        icon=":material/check_circle:"
                    )

    # Read operation
    elif choice == "Read":

        st.header(":material/table_view: View Customer Records")

        search = st.selectbox(
            "Select Search Option",
            [
                "All Records",
                "By Category",
                "By Purchase Amount",
                "By Customer ID"
            ]
        )

        if search == "All Records":

            display_records(view_records())

        elif search == "By Category":

            category = st.selectbox(
                "Select Category",
                categories
            )

            display_records(search_category(category))

        elif search == "By Purchase Amount":

            amount = st.number_input(
                "Minimum Purchase Amount",
                min_value=0.0,
                value=80.0,
                format="%.2f"
            )

            display_records(search_amount(amount))

        elif search == "By Customer ID":

            customer_id = st.number_input(
                "Enter Customer ID",
                min_value=1,
                value=4001,
                step=1,
                format="%d"
            )

            display_records(search_customer(customer_id))

    # Update operation
    elif choice == "Update":

        st.header(":material/edit: Update Customer Record")

        customer_id = st.number_input(
            "Enter Customer ID to Update",
            min_value=1,
            value=4001,
            step=1,
            format="%d"
        )

        df = search_customer(customer_id)

        if df.empty:

            st.warning(
                "Customer ID not found!",
                icon=":material/warning:"
            )

        else:

            st.subheader("Existing Customer Details")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            st.subheader("Modify Customer Details")

            with st.form(
                f"update_{database}_{customer_id}"
            ):

                col1, col2 = st.columns(2)

                with col1:

                    item = st.text_input(
                        "Item Purchased",
                        value=str(
                            df.iloc[0]["item_purchased"]
                        )
                    )

                    amount = st.number_input(
                        "Purchase Amount (USD)",
                        min_value=0.0,
                        value=float(
                            df.iloc[0]["purchase_amount"]
                        ),
                        format="%.2f"
                    )

                with col2:

                    category = st.text_input(
                        "Category",
                        value=str(df.iloc[0]["category"])
                    )

                submit = st.form_submit_button(
                    "Update Record",
                    use_container_width=True,
                    icon=":material/edit:"
                )

                if submit:

                    if not item.strip() or not category.strip():

                        st.warning(
                            "Please fill all required fields!",
                            icon=":material/warning:"
                        )

                    else:

                        update_record(
                            customer_id,
                            item.strip(),
                            category.strip(),
                            amount
                        )

                        st.success(
                            "Customer record updated successfully!",
                            icon=":material/check_circle:"
                        )

                        st.write("Updated Customer Details")

                        display_records(
                            search_customer(customer_id)
                        )

    # Delete operation
    elif choice == "Delete":

        st.header(":material/delete: Delete Customer Record")

        customer_id = st.number_input(
            "Enter Customer ID to Delete",
            min_value=1,
            value=4001,
            step=1,
            format="%d"
        )

        df = search_customer(customer_id)

        if df.empty:

            st.warning(
                "Customer ID not found!",
                icon=":material/warning:"
            )

        else:

            st.subheader("Customer Record to Delete")

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            confirm = st.checkbox(
                "I confirm that I want to delete this record",
                key=f"delete_{database}_{customer_id}"
            )

            if st.button(
                "Delete Record",
                use_container_width=True,
                icon=":material/delete:"
            ):

                if confirm:

                    deleted = delete_record(customer_id)

                    if deleted:

                        st.success(
                            "Customer record deleted successfully!",
                            icon=":material/check_circle:"
                        )

                    else:

                        st.warning(
                            "Customer ID not found!",
                            icon=":material/warning:"
                        )

                else:

                    st.warning(
                        "Please confirm deletion!",
                        icon=":material/warning:"
                    )

# Exception handling
except Exception as e:

    st.error(
        f"Error: {e}",
        icon=":material/error:"
    )
