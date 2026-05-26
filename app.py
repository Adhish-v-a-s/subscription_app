from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
from datetime import datetime

app = Flask(__name__)


def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",                 
        password="Root",    
        database="SubscriptionManager"
    )


@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True) 

  
    cursor.execute("SELECT * FROM Categories")
    categories = cursor.fetchall()

   
    cursor.execute("""
        SELECT s.*, c.category_name 
        FROM Subscriptions s
        LEFT JOIN Categories c ON s.category_id = c.category_id
        WHERE s.user_id = 1
    """)
    subscriptions = cursor.fetchall()

    cursor.close()
    conn.close()
    
   
    return render_template('index.html', categories=categories, subscriptions=subscriptions)


@app.route('/add_subscription', methods=['POST'])
def add_subscription():
    
    service_name = request.form['service_name']
    category_id = request.form['category_id']
    cost = request.form['cost']
    billing_cycle = request.form['billing_cycle']
    start_date = request.form['start_date']

  
    conn = get_db_connection()
    cursor = conn.cursor()
    sql = """
        INSERT INTO Subscriptions (user_id, service_name, category_id, cost, billing_cycle, start_date, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    
    values = (1, service_name, category_id, cost, billing_cycle, start_date, 'Active')
    
    cursor.execute(sql, values)
    conn.commit() 
    
    cursor.close()
    conn.close()

   
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
