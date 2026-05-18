from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from datetime import datetime

app = Flask(__name__)

# Function to establish a fresh connection to your MySQL database
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",                 # Replace with your MySQL username if different
        password="Root",    # REPLACE THIS WITH YOUR ACTUAL MYSQL PASSWORD
        database="SubscriptionManager"
    )

# ROUTE 1: Home page - Displays the form and current subscriptions
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True) # Returns data as a Python dictionary

    # 1. Fetch categories to populate our HTML form dropdown menu
    cursor.execute("SELECT * FROM Categories")
    categories = cursor.fetchall()

    # 2. Fetch current active subscriptions for our test user (user_id = 1)
    cursor.execute("""
        SELECT s.*, c.category_name 
        FROM Subscriptions s
        LEFT JOIN Categories c ON s.category_id = c.category_id
        WHERE s.user_id = 1
    """)
    subscriptions = cursor.fetchall()

    cursor.close()
    conn.close()
    
    # Send this database data straight to our HTML template frontend
    return render_template('index.html', categories=categories, subscriptions=subscriptions)

# ROUTE 2: API endpoint to handle form submissions (POST request)
@app.route('/add_subscription', methods=['POST'])
def add_subscription():
    # Grab data entered into the HTML form fields by the user
    service_name = request.form['service_name']
    category_id = request.form['category_id']
    cost = request.form['cost']
    billing_cycle = request.form['billing_cycle']
    start_date = request.form['start_date']

    # Insert the new record safely into the MySQL Subscriptions table
    conn = get_db_connection()
    cursor = conn.cursor()
    sql = """
        INSERT INTO Subscriptions (user_id, service_name, category_id, cost, billing_cycle, start_date, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    # Hardcoding user_id as 1 for our default user
    values = (1, service_name, category_id, cost, billing_cycle, start_date, 'Active')
    
    cursor.execute(sql, values)
    conn.commit() # Save changes to the database
    
    cursor.close()
    conn.close()

    # Refresh the home page to show the newly added subscription
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)