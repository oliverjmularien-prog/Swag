from main import Agritrend, load_records_from_db
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "..", "agritrend.db")

trends = Agritrend()
records = load_records_from_db(DB_PATH)
trends.set_records(records)
trends.analyze_data()

def get_db_path():
    return os.path.join(os.path.dirname(__file__), "..", "..", "agritrend.db")