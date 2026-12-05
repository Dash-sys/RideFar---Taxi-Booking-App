# storage.py - reads and writes the text files in the data folder
# Each line in a file is one object, with the fields separated by |
# When we move to sqlite3 later, only this file should need to change.

import os

from models import Customer, Driver, Admin, Destination, Booking, Payment

# the data folder sits next to this file, so the app works from any folder
DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

USERS_FILE = "users.txt"
DESTINATIONS_FILE = "destinations.txt"
BOOKINGS_FILE = "bookings.txt"
PAYMENTS_FILE = "payments.txt"


def read_lines(filename):
    path = os.path.join(DATA_FOLDER, filename)
    lines = []
    if not os.path.exists(path):  # first run: nothing saved yet
        return lines
    file = open(path, "r", encoding="utf-8")
    for line in file:
        line = line.strip()
        if line != "":
            lines.append(line)
    file.close()
    return lines


def write_lines(filename, lines):
    if not os.path.exists(DATA_FOLDER):
        os.mkdir(DATA_FOLDER)
    path = os.path.join(DATA_FOLDER, filename)
    file = open(path, "w", encoding="utf-8")
    for line in lines:
        file.write(line + "\n")
    file.close()


def save_all(filename, objects):
    # every class has a to_line() method, so this works for all of them
    lines = []
    for item in objects:
        lines.append(item.to_line())
    write_lines(filename, lines)


# In the load functions, a line with the wrong number of fields is skipped,
# so one badly edited line does not crash the whole app.

def load_users():
    users = []
    for line in read_lines(USERS_FILE):
        parts = line.split("|")
        if len(parts) != 6:
            continue
        role = parts[0]
        if role == "customer":
            users.append(Customer(parts[1], parts[2], parts[3], parts[4], parts[5]))
        elif role == "driver":
            users.append(Driver(parts[1], parts[2], parts[3], parts[4], parts[5]))
        elif role == "admin":
            users.append(Admin(parts[1], parts[2], parts[3], parts[4], parts[5]))
    return users


def load_destinations():
    destinations = []
    for line in read_lines(DESTINATIONS_FILE):
        parts = line.split("|")
        if len(parts) != 2:
            continue
        destinations.append(Destination(parts[0], int(parts[1])))
    return destinations


def load_bookings():
    bookings = []
    for line in read_lines(BOOKINGS_FILE):
        parts = line.split("|")
        if len(parts) != 9:
            continue
        bookings.append(Booking(int(parts[0]), parts[1], parts[2], parts[3],
                                parts[4], int(parts[5]), parts[6], parts[7], parts[8]))
    return bookings


def load_payments():
    payments = []
    for line in read_lines(PAYMENTS_FILE):
        parts = line.split("|")
        if len(parts) != 5:
            continue
        payments.append(Payment(int(parts[0]), int(parts[1]), int(parts[2]),
                                parts[3], parts[4]))
    return payments