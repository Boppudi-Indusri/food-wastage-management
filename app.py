import streamlit as st
import sqlite3
import pandas as pd
import os

# Create DB automatically if not exists
if not os.path.exists("database.db"):
    conn = sqlite3.connect("database.db")

    providers = pd.read_csv("data/providers_data.csv")
    receivers = pd.read_csv("data/receivers_data.csv")
    food = pd.read_csv("data/food_listings_data.csv")
    claims = pd.read_csv("data/claims_data.csv")

    providers.to_sql("providers", conn, if_exists="replace", index=False)
    receivers.to_sql("receivers", conn, if_exists="replace", index=False)
    food.to_sql("food_listings", conn, if_exists="replace", index=False)
    claims.to_sql("claims", conn, if_exists="replace", index=False)

    conn.close()

conn = sqlite3.connect("database.db")

st.set_page_config(page_title="Food Wastage System", layout="wide")
st.title("🍱 Local Food Wastage Management System")

menu = st.sidebar.radio("Menu", ["Dashboard", "View Tables", "SQL Queries"])

# ---------------- DASHBOARD ----------------
if menu == "Dashboard":
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Food", pd.read_sql("SELECT SUM(Quantity) FROM food_listings", conn).iloc[0,0])
    col2.metric("Providers", pd.read_sql("SELECT COUNT(*) FROM providers", conn).iloc[0,0])
    col3.metric("Receivers", pd.read_sql("SELECT COUNT(*) FROM receivers", conn).iloc[0,0])

# ---------------- VIEW TABLES ----------------
elif menu == "View Tables":
    table = st.selectbox("Select Table", ["providers", "receivers", "food_listings", "claims"])
    df = pd.read_sql(f"SELECT * FROM {table}", conn)
    st.dataframe(df)

# ---------------- SQL QUERIES ----------------
elif menu == "SQL Queries":

    queries = {
        "1 Providers per City":
        "SELECT City, COUNT(*) FROM providers GROUP BY City",

        "2 Receivers per City":
        "SELECT City, COUNT(*) FROM receivers GROUP BY City",

        "3 Provider Contribution":
        "SELECT Provider_Type, SUM(Quantity) FROM food_listings GROUP BY Provider_Type ORDER BY SUM(Quantity) DESC",

        "4 Providers in Chennai":
        "SELECT Name, Contact FROM providers WHERE City='Chennai'",

        "5 Top Receiver":
        """SELECT r.Name, COUNT(*) FROM receivers r
           JOIN claims c ON r.Receiver_ID=c.Receiver_ID
           GROUP BY r.Name ORDER BY COUNT(*) DESC LIMIT 1""",

        "6 Total Food":
        "SELECT SUM(Quantity) FROM food_listings",

        "7 City with Most Listings":
        "SELECT Location, COUNT(*) FROM food_listings GROUP BY Location ORDER BY COUNT(*) DESC LIMIT 1",

        "8 Food Type Distribution":
        "SELECT Food_Type, COUNT(*) FROM food_listings GROUP BY Food_Type",

        "9 Meal Type Distribution":
        "SELECT Meal_Type, COUNT(*) FROM food_listings GROUP BY Meal_Type",

        "10 Expiring Soon":
        "SELECT Food_Name, Expiry_Date FROM food_listings WHERE Expiry_Date <= DATE('now','+2 days')",

        "11 Claims per Food":
        "SELECT Food_ID, COUNT(*) FROM claims GROUP BY Food_ID",

        "12 Claim Status Count":
        "SELECT Status, COUNT(*) FROM claims GROUP BY Status",

        "13 Claim Status %":
        "SELECT Status, COUNT(*)*100.0/(SELECT COUNT(*) FROM claims) FROM claims GROUP BY Status",

        "14 Top Provider":
        """SELECT f.Provider_ID, COUNT(*) FROM claims c
           JOIN food_listings f ON c.Food_ID=f.Food_ID
           WHERE c.Status='Completed'
           GROUP BY f.Provider_ID ORDER BY COUNT(*) DESC LIMIT 1""",

        "15 Avg Quantity per Receiver":
        """SELECT r.Name, AVG(f.Quantity)
           FROM receivers r
           JOIN claims c ON r.Receiver_ID=c.Receiver_ID
           JOIN food_listings f ON c.Food_ID=f.Food_ID
           GROUP BY r.Name"""
    }

    selected_query = st.selectbox("Choose Query", list(queries.keys()))

    df = pd.read_sql(queries[selected_query], conn)
    st.dataframe(df)

    # Chart (if possible)
    if df.shape[1] >= 2:
        try:
            st.bar_chart(df.set_index(df.columns[0]))
        except:
            pass