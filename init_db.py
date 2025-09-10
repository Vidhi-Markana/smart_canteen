import os
from dotenv import load_dotenv
import mysql.connector

load_dotenv()

def main():
    """
    Initialize the database using schema.sql.
    Reads all SQL statements and executes them sequentially.
    """
    # Connect to MySQL
    conn = mysql.connector.connect(
        host=os.getenv('DB_HOST', '127.0.0.1'),
        port=int(os.getenv('DB_PORT', 3306)),
        user=os.getenv('DB_USER', 'root'),
        password=os.getenv('DB_PASSWORD', ''),
        database=os.getenv('DB_NAME', 'smart_canteen'),
    )
    cursor = conn.cursor()

    # Read SQL schema file
    schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
    with open(schema_path, 'r', encoding='utf-8') as f:
        sql = f.read()

    # Execute each statement
    for statement in [s.strip() for s in sql.split(';') if s.strip()]:
        cursor.execute(statement)

    conn.commit()
    cursor.close()
    conn.close()
    print('Database initialized successfully.')

if __name__ == '__main__':
    main()
