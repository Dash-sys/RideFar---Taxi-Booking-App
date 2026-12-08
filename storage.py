# storage.py - reads and writes the text files in the data folder
# Each line in a file is one object, with the fields separated by |
# When we move to sqlite3 later, only this file should need to change.

import os
import sqlite3

from models import Customer, Driver, Admin, Destination, Booking, Payment

# the data folder sits next to this file, so the app works from any folder
DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taxi.db")

USERS_FILE = "users"
DESTINATIONS_FILE = "destinations"
BOOKINGS_FILE = "bookings"
PAYMENTS_FILE = "payments"


def connect():
    return sqlite3.connect(DB_FILE)

def create_tables():
    conn = connect()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            role TEXT,
            password TEXT,
            name TEXT,
            address TEXT, 
            phone TEXT
        );
        CREATE TABLE IF NOT EXISTS destinations (
            name TEXT PRIMARY KEY,
            fare INTEGER
        );
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id INTEGER PRIMARY KEY,
            customer_email TEXT,
            driver_email TEXT,
            pickup TEXT,
            destination TEXT,
            fare INTEGER,
            date TEXT,
            time TEXT,
            status TEXT
        );
        CREATE TABLE IF NOT EXISTS payments (
            payment_id INTEGER PRIMARY KEY,
            booking_id INTEGER,
            amount INTEGER,
            method TEXT,
            status TEXT
        );
    """)
    conn.commit()
    conn.close()

def save_all(table, objects):
    conn = connect()
    conn.execute("DELETE FROM " + table)
    for item in objects:
        row = item.to_row()
        marks = ",".join("?" * len(row))
        conn.execute("INSERT INTO " + table + " VALUES (" + marks + ")", row)
    conn.commit()
    conn.close()

def load_users():
    conn = connect()
    rows = conn.execute("SELECT email, role, password, name, address, phone "
                        "FROM users ORDER BY rowid").fetchall()
    conn.close()
    users = []
    for row in rows:
        email, role, password, name, address, phone = row
        if role == "customer":
            users.append(Customer(email, password, name, address, phone))
        elif role == "driver":
            users.append(Driver(email, password, name, address, phone))
        elif role == "admin":
            users.append(Admin(email, password, name, address, phone))
    return users

def load_destinations():
    conn = connect()
    rows = conn.execute("SELECT name, fare FROM destinations "
                        "ORDER BY rowid").fetchall()
    conn.close()
    destinations = []
    for row in rows:
        destinations.append(Destination(row[0], row[1]))
    return destinations

def load_bookings():
    conn = connect()
    rows = conn.execute("SELECT booking_id, customer_email, driver_email, pickup, "
                        "destination, fare, date, time, status "
                        "FROM bookings ORDER BY booking_id").fetchall()
    conn.close()
    bookings = []
    for row in rows:
        bookings.append(Booking(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8]))
    return bookings

def load_payments():
    conn = connect()
    rows = conn.execute(
        "SELECT payment_id, booking_id, amount, method, status "
        "FROM payments ORDER BY payment_id"
    ).fetchall()
    conn.close()

    payments = []
    for row in rows:
        payments.append(
            Payment(row[0], row[1], row[2], row[3], row[4])
        )
    return payments

create_tables()