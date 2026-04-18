import streamlit as st
import sqlite3
import pandas as pd

# DB Connection
conn = sqlite3.connect("database.db")

st.set_page_config(page_title="Food Wastage System", layout="wide")
st.title("🍱 Local Food Wastage Management System")

# Sidebar
menu = st.sidebar.selectbox("Menu", [
    "Dashboard",
    "View Food",
    "SQL Queries"
])

# ---------------- DASHBOARD ----------------
if menu == "Dashboard":
    st.subheader("📊 Overview")

    col1, col2, col3 = st.columns(3)

    total_food = pd.read_sql("SELECT SUM(Quantity) FROM food_listings", conn).iloc[0,0]
    total_providers = pd.read_sql("SELECT COUNT(*) FROM providers", conn).iloc[0,0]
    total_receivers = pd.read_sql("SELECT COUNT(*) FROM receivers", conn).iloc[0,0]

    col1.metric("Total Food", total_food)
    col2.metric("Providers", total_providers)
    col3.metric("Receivers", total_receivers)

# ---------------- VIEW DATA ----------------
elif menu == "View Food":
    st.subheader("📦 Food Listings")

    city = st.selectbox("Filter by City",
        ["All"] + list(pd.read_sql("SELECT DISTINCT Location FROM food_listings", conn)["Location"])
    )

    if city == "All":
        df = pd.read_sql("SELECT * FROM food_listings", conn)
    else:
        df = pd.read_sql(f"SELECT * FROM food_listings WHERE Location='{city}'", conn)

    st.dataframe(df)

# ---------------- SQL QUERIES ----------------
elif menu == "SQL Queries":

    st.subheader("📊 SQL Analysis")

    query = st.selectbox("Select Query", [

        "1. Providers per City",
        "2. Receivers per City",
        "3. Provider Contribution",
        "4. Providers in Chennai",
        "5. Top Receiver",
        "6. Total Food",
        "7. City with Most Listings",
        "8. Food Type Distribution",
        "9. Meal Type Distribution",
        "10. Expiring Soon",
        "11. Claims per Food",
        "12. Claim Status Count",
        "13. Claim Status %",
        "14. Top Provider (Successful Claims)",
        "15. Avg Quantity per Receiver"
    ])

    if query == "1. Providers per City":
        sql = "SELECT City, COUNT(*) FROM providers GROUP BY City"

    elif query == "2. Receivers per City":
        sql = "SELECT City, COUNT(*) FROM receivers GROUP BY City"

    elif query == "3. Provider Contribution":
        sql = "SELECT Provider_Type, SUM(Quantity) FROM food_listings GROUP BY Provider_Type ORDER BY SUM(Quantity) DESC"

    elif query == "4. Providers in Chennai":
        sql = "SELECT Name, Contact FROM providers WHERE City='Chennai'"

    elif query == "5. Top Receiver":
        sql = """
        SELECT r.Name, COUNT(*) 
        FROM receivers r
        JOIN claims c ON r.Receiver_ID=c.Receiver_ID
        GROUP BY r.Name ORDER BY COUNT(*) DESC LIMIT 1
        """

    elif query == "6. Total Food":
        sql = "SELECT SUM(Quantity) FROM food_listings"

    elif query == "7. City with Most Listings":
        sql = "SELECT Location, COUNT(*) FROM food_listings GROUP BY Location ORDER BY COUNT(*) DESC LIMIT 1"

    elif query == "8. Food Type Distribution":
        sql = "SELECT Food_Type, COUNT(*) FROM food_listings GROUP BY Food_Type"

    elif query == "9. Meal Type Distribution":
        sql = "SELECT Meal_Type, COUNT(*) FROM food_listings GROUP BY Meal_Type"

    elif query == "10. Expiring Soon":
        sql = "SELECT Food_Name, Expiry_Date FROM food_listings WHERE Expiry_Date <= DATE('now','+2 days')"

    elif query == "11. Claims per Food":
        sql = "SELECT Food_ID, COUNT(*) FROM claims GROUP BY Food_ID"

    elif query == "12. Claim Status Count":
        sql = "SELECT Status, COUNT(*) FROM claims GROUP BY Status"

    elif query == "13. Claim Status %":
        sql = """
        SELECT Status,
        COUNT(*)*100.0/(SELECT COUNT(*) FROM claims)
        FROM claims GROUP BY Status
        """

    elif query == "14. Top Provider (Successful Claims)":
        sql = """
        SELECT f.Provider_ID, COUNT(*)
        FROM claims c
        JOIN food_listings f ON c.Food_ID=f.Food_ID
        WHERE c.Status='Completed'
        GROUP BY f.Provider_ID
        ORDER BY COUNT(*) DESC LIMIT 1
        """

    elif query == "15. Avg Quantity per Receiver":
        sql = """
        SELECT r.Name, AVG(f.Quantity)
        FROM receivers r
        JOIN claims c ON r.Receiver_ID=c.Receiver_ID
        JOIN food_listings f ON c.Food_ID=f.Food_ID
        GROUP BY r.Name
        """

    # Run query
    df = pd.read_sql(sql, conn)
    st.dataframe(df)

    # Chart (optional)
    try:
        st.bar_chart(df)
    except:
        pass