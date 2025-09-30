import os
import pandas as pd
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)

load_dotenv()

# --- Configuration ---
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_NAME = os.getenv("DB_NAME", "electric_prices")
DB_PORT = os.getenv("DB_PORT", 3307)

# --- Database Connection ---
try:
    engine = create_engine(
        f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    logging.info("Successfully connected to the database.")
except Exception as e:
    logging.error(f"Error connecting to the database: {e}")
    exit(1)


# --- Table Creation ---
def create_table():
    try:
        logging.info("Creating table 'electric_prices' if it doesn't exist...")
        create_table_query = """
        CREATE TABLE IF NOT EXISTS electric_prices (
            Date DATETIME,
            Price FLOAT
        );
        """
        with engine.connect() as connection:
            connection.execute(text(create_table_query))
        logging.info("Table 'electric_prices' created or already exists.")
    except Exception as e:
        logging.error(f"Error creating table: {e}")
        exit(1)


# --- Data Seeding ---
def seed_data():
    try:
        logging.info("Starting data seeding...")

        # Correctly read the CSV and handle column names
        df = pd.read_csv("data/Electric_prices.csv")
        df.rename(columns={"Date": "Date", "Price": "Price"}, inplace=True)

        # Drop the unnamed column if it exists
        if "Unnamed: 0" in df.columns:
            df = df.drop(columns=["Unnamed: 0"])

        df["Date"] = pd.to_datetime(df["Date"])
        df = df.where(pd.notnull(df), None)

        try:
            df.to_sql("electric_prices", con=engine, if_exists="append", index=False)
            logging.info(f"Successfully seeded {len(df)} rows.")
        except Exception as e:
            logging.error(f"Error inserting data into the database: {e}")

    except Exception as e:
        logging.error(f"An error occurred during data seeding: {e}")


if __name__ == "__main__":
    create_table()
    seed_data()
