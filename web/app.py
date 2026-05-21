import os
import requests
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Backend API URL resolved from environment variable
API_URL = os.environ.get("API_URL", "http://api:8080")

@app.route('/', methods=['GET'])
def index():
    """Retrieve all items from the API and display the inventory dashboard."""
    barang_list = []
    error_msg = None
    try:
        response = requests.get(f"{API_URL}/barang", timeout=5)
        if response.status_code == 200:
            barang_list = response.json()
        else:
            error_msg = f"API Backend error: Status {response.status_code}"
    except requests.exceptions.RequestException as e:
        error_msg = "Cannot connect to Backend API. Please verify that the API service is running."
        print(f"Error connecting to backend: {e}")

    return render_template('index.html', barang_list=barang_list, error=error_msg)

@app.route('/add', methods=['POST'])
def add():
    """Submit new item form data to the Backend API and redirect back to the home page."""
    nama = request.form.get('nama')
    harga = request.form.get('harga')

    if nama and harga:
        try:
            payload = {
                "nama": nama.strip(),
                "harga": int(harga)
            }
            # Post request to the API to save the new item
            response = requests.post(f"{API_URL}/barang", json=payload, timeout=5)
            if response.status_code != 201:
                print(f"Failed to add barang. API response: {response.text}")
        except Exception as e:
            print(f"Error submitting form to API: {e}")

    return redirect(url_for('index'))

if __name__ == '__main__':
    # Run the frontend web server on port 5000 as requested
    app.run(host='0.0.0.0', port=5000, debug=False)
