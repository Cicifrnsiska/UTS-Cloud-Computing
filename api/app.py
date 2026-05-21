import os
import time
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, request, jsonify

app = Flask(__name__)

# Load database configuration from environment variables with defaults
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = os.environ.get("DB_NAME", "kompos_db")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "postgres")

def get_db_connection():
    """Establish a connection to the PostgreSQL database with retry logic."""
    retries = 10
    connection = None
    while retries > 0:
        try:
            connection = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            return connection
        except psycopg2.OperationalError as e:
            print(f"Database connection failed: {e}. Retrying in 3 seconds... ({retries} retries left)")
            retries -= 1
            time.sleep(3)
    raise Exception("Could not connect to the database after multiple retries.")

def init_db():
    """Create the required 'barang' table if it does not exist."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS barang (
                    id SERIAL PRIMARY KEY,
                    nama VARCHAR(255) NOT NULL,
                    harga INTEGER NOT NULL
                );
            """)
            conn.commit()
            print("Database initialized and 'barang' table checked/created successfully.")
    except Exception as e:
        print(f"Error during database initialization: {e}")
        conn.rollback()
    finally:
        conn.close()

# Initialize the database table on application start
init_db()

@app.route('/barang', methods=['GET'])
def get_barang():
    """Retrieve all items from the 'barang' table as JSON."""
    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, nama, harga FROM barang ORDER BY id ASC;")
            items = cur.fetchall()
            return jsonify(items), 200
    except Exception as e:
        return jsonify({"error": "Failed to retrieve items", "details": str(e)}), 500
    finally:
        conn.close()

@app.route('/barang', methods=['POST'])
def add_barang():
    """
    Insert a new item into the 'barang' table.
    Accepts JSON body:
    {
      "nama": "...",
      "harga": 123
    }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid or missing JSON payload"}), 400

    nama = data.get("nama")
    harga = data.get("harga")

    # Input validation
    if not nama or not isinstance(nama, str) or not nama.strip():
        return jsonify({"error": "Field 'nama' is required and must be a non-empty string"}), 400
    if harga is None or not isinstance(harga, (int, float)) or isinstance(harga, bool):
        return jsonify({"error": "Field 'harga' is required and must be a numeric value"}), 400

    conn = get_db_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "INSERT INTO barang (nama, harga) VALUES (%s, %s) RETURNING id, nama, harga;",
                (nama.strip(), int(harga))
            )
            new_item = cur.fetchone()
            conn.commit()
            return jsonify(new_item), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"error": "Failed to insert item", "details": str(e)}), 500
    finally:
        conn.close()

if __name__ == '__main__':
    # Fallback to Flask's built-in development server if run directly (runs on port 8080)
    app.run(host='0.0.0.0', port=8080, debug=False)
