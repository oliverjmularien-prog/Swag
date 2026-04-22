import os
import sys
import sqlite3

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from data_loader import DataLoader

def main():
    # opens the database file and creates if it does not exist
    db_path = os.path.join(os.path.dirname(__file__), "agritrend.db")
    conn = sqlite3.connect(db_path)
    print("Database path:", db_path)

    # object used to run SQL commands!
    cursor = conn.cursor()


    # each of these execute functions create each desired table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS records (
        id INTEGER PRIMARY KEY,
        program TEXT NOT NULL,
        year INTEGER NOT NULL,
        state TEXT NOT NULL,
        county TEXT NOT NULL,
        commodity TEXT NOT NULL,
        data_item TEXT NOT NULL,
        value REAL NOT NULL,
        unit TEXT NOT NULL
    )
    """)

    # each of these execute functions create each desired table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL UNIQUE,
        hashed_password TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        created_at TEXT NOT NULL,
        reset_password_code TEXT NOT NULL
    )
    """)

    # each of these execute functions create each desired table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS saved_commodities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL,
        commodity TEXT NOT NULL,
        UNIQUE(username, commodity)
    )
    """)



    # creates a loader using prexisting code
    loader = DataLoader()
    # loads the CSV record//saves the recirds data
    records = loader.load_csv("data/MAINE-VERMONT-NEWHAMPSHIRE-CROPS-AND-LIVESTOCK-DATA_2018-2025.csv")

    # deletes data to not form duplicates
    cursor.execute("DELETE FROM records")

    # itterates through each record, inserts the record's data into each column for the "records" data table;
    # has  placeholder values w/ ?, ?, ?, those same values are replaces with the tuple after with ... record.program, record.year . . . 
    for record in records:
        cursor.execute("""
            INSERT INTO records (program, year, state, county, commodity, data_item, value, unit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record.program,
            record.year,
            record.state,
            record.county,
            record.commodity,
            record.data_item,
            record.value,
            record.unit
        ))

    ## debug to assure the records are filled!
    print("Loaded records:", len(records))
    cursor.execute("SELECT COUNT(*) FROM records")
    print("Rows in records table:", cursor.fetchone()[0])


    # commits changes then closes
    conn.commit()
    conn.close()



if __name__ == "__main__":
    main()
