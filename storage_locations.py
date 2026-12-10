# This File is to read and write the data stored in the SQLite "Database"
# Only this file needs to know that SQLite is used. main.py just calls the load and save functions.

import os
import sqlite3
from objects import Traveler, Driver, Admin, Destination, Booking, Payment

Database_Folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Database")
Database_File = os.path.join(Database_Folder, "Taxi.db")

# The name of each table in the database (these used to be the text file names)
Accounts_File = "Accounts"
Destinations_File = "Destinations"
Bookings_File = "Bookings"
Payments_File = "Payments"


def database_connect():
    if not os.path.exists(Database_Folder):
        os.makedirs(Database_Folder)
    return sqlite3.connect(Database_File)

def create_Tables():
    #Creates the tables if they are not there yet (so this is safe to run every time)
    Connection = database_connect()
    Connection.executescript("""
        CREATE TABLE IF NOT EXISTS Accounts (
            LevelOfClearance TEXT, DisplayName TEXT PRIMARY KEY, IDKey TEXT,
            FirstName TEXT, LastName TEXT, ContactNumber TEXT, EmailAddress TEXT, HomeAddress TEXT,
            DriversPermitID TEXT, RegisteredVehicle TEXT, LicensePlate TEXT
        );
        CREATE TABLE IF NOT EXISTS Destinations (
            LocationName TEXT PRIMARY KEY, CostOfTravel INTEGER
        );
        CREATE TABLE IF NOT EXISTS Bookings (
            Request_ID INTEGER PRIMARY KEY, Traveler_DisplayName TEXT, Driver_DisplayName TEXT,
            PickupLocation TEXT, Destination TEXT, Cost INTEGER, TravelDate TEXT, TravelTime TEXT,
            Booking_Status TEXT
        );
        CREATE TABLE IF NOT EXISTS Payments (
            Payment_ID INTEGER PRIMARY KEY, Request_ID INTEGER, Amount INTEGER, Method TEXT,
            Payment_Status TEXT
        );
    """)
    Connection.commit()
    Connection.close()

def file_save(TableName, stored_data):
    #Rewrites the whole table using the "database_row" method we made in objects.py
    Connection = database_connect()
    Connection.execute("DELETE FROM " + TableName)
    for values in stored_data:
        Row = values.database_row()
        Placeholders = ",".join("?" * len(Row))
        Connection.execute("INSERT INTO " + TableName + " VALUES (" + Placeholders + ")", Row)
    Connection.commit()
    Connection.close()

def file_read(TableName):
    #Gives back every row of the table (in the order they were saved)
    Connection = database_connect()
    Rows = Connection.execute("SELECT * FROM " + TableName + " ORDER BY rowid").fetchall()
    Connection.close()
    return Rows

def load_Accounts():
    Accounts = []
    for Data_Parts in file_read(Accounts_File):
        LevelOfClearance = Data_Parts[0]
        Common = Data_Parts[1:8] # username, password, first, last, contact, email, address
        if LevelOfClearance == "Traveler":
            Accounts.append(Traveler(*Common))
        elif LevelOfClearance == "Driver":
            Accounts.append(Driver(*Common, Data_Parts[8], Data_Parts[9], Data_Parts[10]))
        elif LevelOfClearance == "Administrator":
            Accounts.append(Admin(*Common))
    return Accounts

def load_Destinations():
    Destinations = []
    for Data_Parts in file_read(Destinations_File):
        Destinations.append(Destination(Data_Parts[0], Data_Parts[1]))
    return Destinations

def load_Bookings():
    Bookings = []
    for Data_Parts in file_read(Bookings_File):
        Bookings.append(Booking(*Data_Parts))
    return Bookings

def load_Payments():
    Payments = []
    for Data_Parts in file_read(Payments_File):
        Payments.append(Payment(*Data_Parts))
    return Payments


create_Tables() # runs once when this file is imported