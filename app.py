# app.py
from flask import Flask, render_template, request, jsonify
import sqlite3
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path

app = Flask(__name__)

DB_PATH = Path('data/contacts.db')

EMAIL_RE = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
PHONE_RE = re.compile(r"^[0-9+\-\s]{7,20}$")

# ==== EMAIL CONFIG ====
SENDER_EMAIL = "somasuryachandra10@gmail.com"  # Your Gmail
SENDER_PASSWORD = "hgbrjerjuvpqfigb"  # Your Gmail App Password
RECEIVER_EMAIL = "suryachandrasoma@gmail.com"  # Where you want to receive contact form submissions

def init_db_if_missing():
    if not DB_PATH.exists():
        import init_db  # runs the init script

def validate_contact(data):
    errors = []
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    phone = data.get('phone', '').strip()
    service = data.get('service', '').strip()
    preferred_date = data.get('preferred_date', '').strip()
    message = data.get('message', '').strip()

    if not name:
        errors.append("Name is required.")
    if not email or not EMAIL_RE.match(email):
        errors.append("Valid email is required.")
    if phone and not PHONE_RE.match(phone):
        errors.append("Phone number format looks invalid.")
    if not service:
        errors.append("Please select a service.")
    # preferred_date is optional; simple YYYY-MM-DD check
    if preferred_date:
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', preferred_date):
            errors.append("Preferred date must be YYYY-MM-DD.")
    return errors

def send_email(name, email, phone, service, preferred_date, message):
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL
        msg['Subject'] = f"New Service Request from {name}"

        body = f"""
        Name: {name}
        Email: {email}
        Phone: {phone}
        Service: {service}
        Preferred Date: {preferred_date}
        Message: {message}
        """

        msg.attach(MIMEText(body, 'plain'))

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECEIVER_EMAIL, msg.as_string())
    except Exception as e:
        print(f"Error sending email: {e}")

@app.route('/')
def index():
    init_db_if_missing()
    return render_template('index.html')

@app.route('/contact', methods=['POST'])
def contact():
    init_db_if_missing()
    data = request.get_json() or request.form
    errors = validate_contact(data)
    if errors:
        return jsonify({"success": False, "errors": errors}), 400

    name = data.get('name').strip()
    email = data.get('email').strip()
    phone = data.get('phone').strip()
    service = data.get('service').strip()
    preferred_date = data.get('preferred_date').strip()
    message = data.get('message').strip()

    # Store in DB
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO contacts (name, email, phone, service, preferred_date, message)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (name, email, phone, service, preferred_date, message))
    conn.commit()
    conn.close()

    # Send email notification
    send_email(name, email, phone, service, preferred_date, message)

    return jsonify({"success": True, "msg": "Thank you! Your request has been received."})

if __name__ == '__main__':
    init_db_if_missing()
    app.run(debug=True, host='0.0.0.0', port=5000)
