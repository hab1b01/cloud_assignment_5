
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv
import plotly.express as px

load_dotenv()

# --- Database Connection ---
DB_HOST = os.getenv("DB_HOST", '127.0.0.1')
DB_USER = os.getenv("DB_USER", 'root')
DB_PASSWORD = os.getenv("DB_PASSWORD", 'password')
DB_NAME = os.getenv("DB_NAME", 'electric_prices')
DB_PORT = os.getenv("DB_PORT", 3307)

@st.cache_resource
def get_engine():
    return create_engine(f'mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}')

@st.cache_data
def load_data():
    engine = get_engine()
    query = "SELECT * FROM electric_prices"
    df = pd.read_sql(query, engine)
    df['Date'] = pd.to_datetime(df['Date'])
    return df

def main():
    st.set_page_config(layout="wide", page_title="Electric Price Analysis", page_icon=":zap:")
    st.title("Electric Price Analysis Dashboard")

    df = load_data()

    st.header("Electric Price Over Time")
    fig = px.line(df, x='Date', y='Price', title='Electric Price Over Time', template='seaborn')
    st.plotly_chart(fig, use_container_width=True)

    st.header("Price Distribution")
    fig_hist = px.histogram(df, x='Price', nbins=50, title="Price Distribution", template='seaborn')
    st.plotly_chart(fig_hist, use_container_width=True)

    st.header("Summary Statistics")
    st.write(df['Price'].describe())

if __name__ == "__main__":
    main()
