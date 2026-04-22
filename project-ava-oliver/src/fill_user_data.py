import os
import sqlite3
import datetime
import hashlib
import secrets

def find_db_file() -> str:
    """Find the agritrend.db file in the project root."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.normpath(os.path.join(script_dir, "..", "agritrend.db"))

    if not os.path.exists(db_path):
        print(f"Warning: Database file not found: {db_path}")
        return ""

    return db_path

def reset_password_function(reset_password_code, new_password):
    """
    Updates the users table with the new password if the confirmation code
    sucessfully matches up!
    """
    hashed_pass = hashify_password(new_password)
    reset_password_code_new = secrets.token_hex(10)    
    db_path = os.path.join(os.path.dirname(__file__), "..", "agritrend.db")
    db_path = os.path.abspath(db_path) 
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users 
        SET reset_password_code = ?, hashed_password = ?
        WHERE reset_password_code = ?
    """, (reset_password_code_new, hashed_pass, reset_password_code))

    if cursor.rowcount == 0:
        conn.close()
        return False
    conn.commit()
    conn.close()
    return True 
    
def generate_new_reset_code(user_email, username):
    """
    Generates a new password reset code for a user and updates it in the database.
    Returns the reset code if successful, None otherwise.
    """
    reset_password_code = secrets.token_hex(10)    
    db_path = os.path.join(os.path.dirname(__file__), "..", "agritrend.db")
    db_path = os.path.abspath(db_path) 
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE users 
        SET reset_password_code = ? 
        WHERE username = ? AND email = ?
    """, (reset_password_code, username, user_email))
    
    
    if cursor.rowcount == 0:
        conn.close()
        return None  
    
    conn.commit()
    conn.close()
    return reset_password_code


def add_single_user_data(username, email, password):
    """
    This function's goal is to check if it is possible to add a new user
    to the users table in agritrend.db; it pulls from the can_user_register function
    as well as the hashify_password function.
    - If the user doesnt't exist yet or their email, it then adds the account
    info to the database.
    - It also sends the requested password through the hashify_password function
    this will return the new and more secure password to be stored in the db!
    - If successful the function returns a TRUE or a FALSE if non sucessful
    This boolean will be crucial for the webdev side, ie changing back to the
    login page if sucessful or promting the user with a warning saying
    "username or email already exists"
    """
    db_path = os.path.join(os.path.dirname(__file__), "..", "agritrend.db")
    db_path = os.path.abspath(db_path) 
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    if can_user_register(username, email):
        created_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        hashed_password = hashify_password(password)
        reset_password_code = secrets.token_hex(10)
        cursor.execute(
            """INSERT INTO users (username, hashed_password, email, created_at, reset_password_code) 
            VALUES (?, ?, ?, ?, ?)
            """,
            (username, hashed_password, email, created_at, reset_password_code))
        conn.commit()
        conn.close()
        return True
    else:
        conn.commit()
        conn.close()        
        return False

def hashify_password(password):
    """
    takes password as parameter
    encodes it using hash.lib
    returns: new and improved hashed_password!
    """
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    return (hashed_password)


def can_user_register(username, email):
    """
    This function checks if the user data already exists ie can the user register account w/credentials
    ex:
    user inputs epicFarmer42 as username; this function parses through user table in agritrend.db
    if doesnt exist; then sends bool of true; else sends false 
    """
    db_path = find_db_file()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM users WHERE username = ? OR email  = ?",
        (username, email)
    )
    result = bool(cursor.fetchall())
    conn.close()
    result = not result
    return result


def add_user_data():
    """
    This function is used to populate the users table in agritend.db with
    fake user accounts; This can be usefull for testing the features on the website!
    """
    db_path = os.path.join(os.path.dirname(__file__), "..", "agritrend.db")
    db_path = os.path.abspath(db_path) 
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Test data
    usernames = [
        "green_farm23", "tech_guru99", "ava_bakes", "nh_coop", "urban_grower",
        "code_master", "fresh_fields", "data_farmer", "harvest_king", "soil_science"
    ]

    emails = [
        "green23@example.com", "guru99@mail.com", "ava.bakes@gmail.com",
        "coop_nh@outlook.com", "urban.grower@yahoo.com", "code.master@proton.me",
        "fresh.fields@mail.com", "datafarmer@gmail.com", "harvest.king@icloud.com",
        "soil.science@mail.com"
    ]

    passwords = [
        "Farm@123", "T3chPass!", "Bake#456", "Coop2026!", "Grow@789",
        "C0de!Master", "Field$321", "Data#2026", "King!Harvest", "Soil@Lab1"
    ]

    for username, email, password in zip(usernames, emails, passwords):
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        created_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        try:
            cursor.execute(
                """
                INSERT INTO users (username, hashed_password, email, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (username, hashed_password, email, created_at)
            )
            print(f"Inserted user: {username}")
        except sqlite3.IntegrityError:
            print(f"Skipped duplicate user: {username}")

    conn.commit()
    conn.close()
    print("Done adding users.")

def is_username_and_password_valid(username, password):
    """
    This function takes an imput of username and password,
    hashes the given username then checks if it is valid:
    This is particularly usefull with the login feature!
    returns: boolean of true or false
    """
    db_path = find_db_file()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    hashed = hashify_password(password)
    cursor.execute(
        "SELECT * FROM users WHERE username = ? AND hashed_password  = ?",
        (username, hashed)
    )
    result = cursor.fetchall()
    conn.close()
    return bool(result)

if __name__ == "__main__":
    # add_user_data()
    print(add_single_user_data("Oli", "omularien@gmail.com", "PassW"))
    