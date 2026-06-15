import os

from dotenv import load_dotenv
from pathlib import Path
from pysqlcipher3 import dbapi2 as sqlite

BASE_DIR = Path(__file__).parent.parent
DB_path = str(BASE_DIR / "database" / "users.db")
Path(BASE_DIR / "database").mkdir(parents=True, exist_ok=True)

load_dotenv()
secret = os.getenv("DATABASE_KEY")

table_name = "users_table"


def check_database():
    '''
    Checks if users_table exists in the DB
    :return: True if table exists, False otherwise
    '''
    global DB_path, table_name, secret

    with sqlite.connect(DB_path) as connection:
        cursor = connection.cursor()
        cursor.execute(f"PRAGMA key = '{secret}'")

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        result = cursor.fetchone()

        return result is not None


def create_database():
    '''
    Creates a database if it does not exist
    :return: "exists" if database already exists and "created" if a new one had to be made
    '''
    global DB_path, table_name, secret

    with sqlite.connect(DB_path) as connection:
        cursor = connection.cursor()
        cursor.execute(f"PRAGMA key = '{secret}'")

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        result = cursor.fetchone()

        if result:
            return "exists"

        cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    UserObj BLOB,
                    IDNum TEXT PRIMARY KEY
                )
            """)

    return "created"


def insert_user(user: bytes, id: str):
    '''
    Insert a user and their id into database
    :param user: User object as bytes
    :param id: user's ID
    :return: None
    '''
    create_database()
    global DB_path, secret, table_name

    with sqlite.connect(DB_path) as connection:
        cursor = connection.cursor()
        cursor.execute(f"PRAGMA key = '{secret}'")

        try:
            cursor.execute(f"INSERT INTO {table_name} (UserObj, IDNum) VALUES (?, ?)", (user, id))
            connection.commit()
        except sqlite.IntegrityError:
            raise LookupError("Duplicate ID not allowed in database")


def get_user(id: str):
    '''
    Gets a user at specified ID from database
    :param id: the user ID
    :return: User object as bytes
    '''
    if check_database() == False:
        raise LookupError("Table not found")

    global table_name, DB_path, secret

    with sqlite.connect(DB_path) as connection:
        cursor = connection.cursor()
        cursor.execute(f"PRAGMA key = '{secret}'")
        cmd = f"SELECT UserObj FROM {table_name} WHERE IDNum = ?"
        cursor.execute(cmd, (id,))
        face = cursor.fetchone()

        return face


def delete_user(id: str):
    '''
    Deletes a user at the specified ID
    :param id: the user id
    :return: True if deletion successful. False if user not found or if there was an error
    '''
    if check_database() == False:
        raise LookupError("Table not found")

    if get_user(id) is None:
        raise LookupError(f"No User with ID {id} found")

    global table_name, DB_path, secret

    with sqlite.connect(DB_path) as connection:
        cursor = connection.cursor()
        cursor.execute(f"PRAGMA key = '{secret}'")
        cmd = f"DELETE FROM {table_name} WHERE IDNum = ?;"
        cursor.execute(cmd, (id,))

        return cursor.rowcount > 0


def update_user(current_id: str, new_id:str, user: bytes):
    '''
    Replaces a user at specified ID with new ID and user object
    :param current_id: ID of user to be replaced
    :param new_id: ID to change to
    :param user: User object as bytes
    :return: None
    '''
    if check_database() == False:
        raise LookupError("Table not found")

    if get_user(current_id) is None:
        raise LookupError(f"No User with ID {current_id} found")

    global table_name, DB_path, secret

    with sqlite.connect(DB_path) as connection:
        cursor = connection.cursor()
        cursor.execute(f"PRAGMA key = '{secret}'")
        cmd = (f"UPDATE {table_name} SET UserObj = ?, IDNum = ? WHERE IDNum = ?;")
        try:
            cursor.execute(cmd, (user, new_id, current_id))
        except sqlite.IntegrityError:
            raise LookupError("Duplicate ID not allowed in database")



