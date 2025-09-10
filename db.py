import os
import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv

load_dotenv()

def _db_config():
    """
    Return database configuration dictionary from environment variables.
    """
    return {
        'host': os.getenv('DB_HOST', '127.0.0.1'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'smart_canteen'),
        'autocommit': False,
    }

# Initialize a connection pool
pool = pooling.MySQLConnectionPool(
    pool_name="canteen_pool",
    pool_size=5,
    **_db_config()
)

def get_connection():
    """
    Get a connection from the pool.
    Use this in your app to interact with the database.
    """
    return pool.get_connection()
