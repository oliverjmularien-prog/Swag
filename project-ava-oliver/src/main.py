# #!/usr/bin/env python3
# """
# Agritrend - Agricultural Trend Analysis Tool
# Analyzes agriculture data from Maine, Vermont, and New Hampshire (2018-2025)

# Usage:
#     python main.py                    # Auto-detect CSV in ../data/ folder
#     python main.py path/to/data.csv   # Run with specific data file
# """

# import sys
# import os
# import glob
# from typing import List
# from agritrend import Agritrend
# import sqlite3
# from agriculture_record import AgricultureRecord


# def load_records_from_db(db_path: str) -> List[AgricultureRecord]:
#     conn = sqlite3.connect(db_path)
#     cursor = conn.cursor()

#     cursor.execute("""
#         SELECT program, year, state, county, commodity, data_item, value, unit
#         FROM records
#     """)

#     rows = cursor.fetchall()
#     conn.close()

#     records = []
#     for row in rows:
#         record = AgricultureRecord(
#             program=row[0],
#             year=row[1],
#             state=row[2],
#             county=row[3],
#             commodity=row[4],
#             data_item=row[5],
#             value=row[6],
#             unit=row[7]
#         )
#         records.append(record)

#     return records


# def find_db_file() -> str:
#     """Find the agritrend.db file in the project root."""
#     script_dir = os.path.dirname(os.path.abspath(__file__))
#     db_path = os.path.normpath(os.path.join(script_dir, "..", "agritrend.db"))

#     if not os.path.exists(db_path):
#         print(f"Warning: Database file not found: {db_path}")
#         return ""

#     return db_path


# def print_menu():
#     """Print interactive menu options."""
#     print("\n" + "-" * 50)
#     print("  Options:")
#     print("-" * 50)
#     print("  1. Show summary of all trends")
#     print("  2. Show top growing commodities")
#     print("  3. Show declining commodities")
#     print("  4. View specific commodity trend")
#     print("  5. Compare multiple commodities")
#     print("  6. Set year range filter")
#     print("  7. Set state filter")
#     print("  8. Toggle trend mode (Overall/Year-over-Year)")
#     print("  9. Clear all filters")
#     print("  10. Generate HTML report")
#     print("  11. List all commodities/states/years")
#     print("  0. Exit")
#     print("-" * 50)


# def get_year_range_input() -> tuple:
#     """Get year range from user input."""
#     print("\nEnter year range (leave blank for no limit):")

#     start = input("  Start year: ").strip()
#     end = input("  End year: ").strip()

#     start_year = int(start) if start.isdigit() else None
#     end_year = int(end) if end.isdigit() else None

#     return start_year, end_year


# def parse_state_input(state_input: str) -> List[str]:
#     """
#     Parse state input string into list of state names.
#     Handles 'NEW HAMPSHIRE' as a special case since it contains a space.

#     Args:
#         state_input: User input string (e.g., "MAINE VERMONT" or "NEW HAMPSHIRE MAINE")

#     Returns:
#         List of state names
#     """
#     if not state_input.strip():
#         return []

#     # Normalize input
#     text = state_input.upper().strip()
#     states = []

#     # Check for NEW HAMPSHIRE first (since it has a space)
#     if "NEW HAMPSHIRE" in text:
#         states.append("NEW HAMPSHIRE")
#         text = text.replace("NEW HAMPSHIRE", " ")

#     # Split remaining by whitespace and filter empty strings
#     remaining = [s.strip() for s in text.split() if s.strip()]
#     states.extend(remaining)

#     return states


# def interactive_mode(app: Agritrend):
#     """Run the application in interactive mode."""
#     while True:
#         print_menu()

#         # Show current settings
#         mode = app.get_trend_mode()
#         mode_str = "Year-over-Year avg" if mode == "yoy" else "Overall"
#         print(f"  [Current mode: {mode_str}]")

#         choice = input("\nEnter choice (0-11): ").strip()

#         if choice == "0":
#             print("\nGoodbye!")
#             break
#         elif choice == "1":
#             app.display_results()
#         elif choice == "2":
#             n = input("How many to show? (default 5): ").strip()
#             n = int(n) if n.isdigit() else 5
#             app.get_top_growing(n)
#         elif choice == "3":
#             n = input("How many to show? (default 5): ").strip()
#             n = int(n) if n.isdigit() else 5
#             app.get_declining(n)
#         elif choice == "4":
#             app.list_commodities()
#             commodity = input("\nEnter commodity name: ").strip()
#             app.show_trend(commodity)
#         elif choice == "5":
#             app.list_commodities()
#             commodities_str = input(
#                 "\nEnter commodities to compare (comma-separated): "
#             ).strip()
#             commodities = [c.strip() for c in commodities_str.split(",")]
#             app.compare_commodities(commodities)
#         elif choice == "6":
#             app.list_years()
#             start_year, end_year = get_year_range_input()
#             app.set_year_range(start_year, end_year)
#             app.analyze_data()
#         elif choice == "7":
#             app.list_states()
#             print("\n  Enter state name(s) separated by spaces")
#             print("  Example: MAINE VERMONT  or  NEW HAMPSHIRE MAINE")
#             state_input = input("\nEnter state(s) (or blank for all): ").strip()
#             states = parse_state_input(state_input)
#             if app.set_state_filter(states if states else None):
#                 app.analyze_data()
#         elif choice == "8":
#             app.toggle_trend_mode()
#         elif choice == "9":
#             app.clear_all_filters()
#             app.analyze_data()
#         elif choice == "10":
#             filename = input(
#                 "Output filename (default: agritrend_report.html): "
#             ).strip()
#             filename = filename or "agritrend_report.html"
#             app.generate_report(filename)
#         elif choice == "11":
#             app.list_commodities()
#             app.list_states()
#             app.list_years()
#         else:
#             print("Invalid choice. Please try again.")


# def main():
#     """Main entry point for the application."""
#     # Determine data file path
#     if len(sys.argv) > 1:
#         db_path = sys.argv[1]
#     else:
#         db_path = find_db_file()

#     # Check if data file exists
#     if not db_path or not os.path.exists(db_path):
#         print(f"Error: Data file not found")
#         print("\nExpected structure:")
#         print("  project/")
#         print("    ├── src/      (Python files here)")
#         print("    └── data/     (CSV file here)")
#         print("\nOr provide a path: python main.py path/to/data.csv")
#         sys.exit(1)

#     print(f"Using database file: {os.path.basename(db_path)}")

#     # Create and run the application
#     app = Agritrend()

#     # pulls from actual db as apposed to the CSV file!
#     records = load_records_from_db(db_path)
#     app.set_records(records)


#     print(f"Loaded {len(records)} records from database")

#     app.analyze_data()
#     app.display_results()


#     # Show top growing and declining
#     print("\n")
#     app.get_top_growing(n=5)
#     app.get_declining(n=5)

#     # Ask user if they want interactive mode
#     print("\n")
#     response = (
#         input("Would you like to explore the data interactively? (y/n): ")
#         .strip()
#         .lower()
#     )

#     if response == "y":
#         interactive_mode(app)
#     else:
#         # Generate a report before exiting
#         print("\nGenerating HTML report...")
#         app.generate_report("agritrend_report.html")
#         print("\nAnalysis complete!")


# if __name__ == "__main__":
#     main()

#!/usr/bin/env python3
"""
Agritrend - Engine Module
This file now serves as the logic provider for both the Flask app and 
the terminal version.
"""

import sys
import os
import sqlite3
from typing import List
from agritrend import Agritrend
from agriculture_record import AgricultureRecord

# --- DATABASE LOGIC (The Data Provider) ---

def load_records_from_db(db_path: str) -> List[AgricultureRecord]:
    """Connects to SQLite and returns a list of Record objects."""
    if not os.path.exists(db_path):
        # We return an empty list instead of crashing
        return []

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT program, year, state, county, commodity, data_item, value, unit
            FROM records
        """)
        rows = cursor.fetchall()
    except sqlite3.OperationalError:
        # This handles the "no such table" error gracefully
        return []
    finally:
        conn.close()

    records = [
        AgricultureRecord(
            program=r[0], year=r[1], state=r[2], county=r[3],
            commodity=r[4], data_item=r[5], value=r[6], unit=r[7]
        ) for r in rows
    ]
    return records

def find_db_file() -> str:
    """Locates the database file relative to this script."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # Adjust this path based on your actual folder structure
    db_path = os.path.join(script_dir, "agritrend.db")
    
    # Fallback: Check one folder up
    if not os.path.exists(db_path):
        db_path = os.path.normpath(os.path.join(script_dir, "..", "agritrend.db"))
        
    return db_path

# --- INPUT PARSING (Used by both Terminal and Web) ---

def parse_state_input(state_input: str) -> List[str]:
    """Standardizes state strings (e.g. 'new hampshire' -> ['NEW HAMPSHIRE'])"""
    if not state_input or not state_input.strip():
        return []

    text = state_input.upper().strip()
    states = []

    if "NEW HAMPSHIRE" in text:
        states.append("NEW HAMPSHIRE")
        text = text.replace("NEW HAMPSHIRE", " ")

    remaining = [s.strip() for s in text.split() if s.strip()]
    states.extend(remaining)
    return states

# --- EXECUTION LOGIC ---

def get_initialized_app():
    """
    PROFESSIONAL GATEWAY: 
    This is what your app.py should call to get a ready-to-use engine.
    """
    db_path = find_db_file()
    records = load_records_from_db(db_path)
    
    app_engine = Agritrend()
    app_engine.set_records(records)
    app_engine.analyze_data()
    
    return app_engine

# --- TERMINAL ONLY (Kept for backwards compatibility) ---

def main():
    """Main entry point for Terminal users."""
    print("🚀 Starting Agritrend Engine (Terminal Mode)...")
    app = get_initialized_app()
    
    if not app.get_records():
        print("❌ Error: No records found. Check agritrend.db location.")
        sys.exit(1)

    print(f"✅ Loaded {len(app.get_records())} records.")
    print(app.get_top_growing(5))
    
    # You can still call your interactive_mode(app) here if you want
    print("\n[Engine is ready for Flask or Terminal usage]")

if __name__ == "__main__":
    main()