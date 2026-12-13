#This File is to read and Write the corresponding text files found in the "Database"
#Only this file will require changes when moving from text storage to Database Storage in SQlite3

import os
from objects import Traveler, Driver, Admin, Vehicle_Details, Destination, Booking, Payment

Database_Folder = os.path.join(os.path.dirname(__file__), "Database")

Accounts_File = "Accounts.txt"
Details_File = "Vehicle_Details.txt"
Destinations_File = "Destinations.txt"
Bookings_File = "Bookings.txt"
Payments_File = "Payments.txt"

        
def file_read(FileName):
    path = os.path.join(Database_Folder, FileName)
    file = open(path, "a") # The "a" syntax creates the file if it is not there
    file.close()

    File_Data = []
    file = open(path, "r")
    for Data in file:
        Data = Data.strip()
        if Data != "":
            File_Data.append(Data)
    file.close()
    return File_Data

def file_write(FileName, File_Data):
    path = os.path.join(Database_Folder, FileName)
    file = open(path, "w") # The "w" syntax allows editing of the data
    for Data in File_Data:
        file.write(Data + "\n")

    file.close()

def file_save(FileName, stored_data):
    #This uses the "file_write" method we made in objects.py
    File_Data = []
    for values in stored_data:
        File_Data.append(values.file_write())
    file_write(FileName, File_Data)

def load_Accounts():
    Accounts = []

    for Data in file_read(Accounts_File):
        Data_Parts = Data.split("|")
        LevelOfClearance = Data_Parts[0]

        if LevelOfClearance == "Traveler":
            Accounts.append(
                Traveler(
                    Data_Parts[1], Data_Parts[2], Data_Parts[3],
                    Data_Parts[4], Data_Parts[6], Data_Parts[5],
                    Data_Parts[7]
                )
            )
        elif LevelOfClearance == "Driver":
            Accounts.append(
                Driver(
                    Data_Parts[1], Data_Parts[2], Data_Parts[3],
                    Data_Parts[4], Data_Parts[5], Data_Parts[6],
                    Data_Parts[7], Data_Parts[8], Data_Parts[9]
                )
            )

        elif LevelOfClearance == "Administrator":
            Accounts.append(
                Admin(
                    Data_Parts[1], Data_Parts[2], Data_Parts[3],  
                    Data_Parts[4], "Not Given", "Not Given"     
                )
            )

    return Accounts


def load_RegisteredVehicles():
    RegisteredVehicles = []
    for Data in file_read(Details_File):
        Data_Parts = Data.split("|")
        RegisteredVehicles.append(Vehicle_Details(Data_Parts[0], Data_Parts[1], Data_Parts[2], Data_Parts[3]))
    return RegisteredVehicles

def load_Destinations():
    Destinations = []
    for Data in file_read(Destinations_File):
        Data_Parts = Data.split("|")
        Destinations.append(
            Destination(Data_Parts[0], Data_Parts[1])
        )
    return Destinations

def load_Bookings(): 
    Bookings = []
    for Data in file_read(Bookings_File):
        Data_Parts = Data.split("|")
        if len(Data_Parts) == 9:
            Request_ID, Traveler, Driver, Pickup, Destination, Cost, TravelDate, TravelTime, Status = Data_Parts
        elif len(Data_Parts) == 7 and Data_Parts[4] in ("Pending", "Assigned", "Accepted", "Completed", "Cancelled"):
            Request_ID, Traveler, Pickup, Cost, Status, Driver, Destination = Data_Parts
            TravelDate = ""
            TravelTime = ""
        elif len(Data_Parts) == 7 and Data_Parts[5] in ("Pending", "Assigned", "Accepted", "Completed", "Cancelled"):
            Request_ID, Traveler, Pickup, Destination, Cost, Status, Driver = Data_Parts
            TravelDate = ""
            TravelTime = ""
        else:
            raise ValueError(f"Invalid booking record: {Data}")

        Bookings.append(
            Booking(
                int(Request_ID),
                Traveler,
                Driver,
                Pickup,
                Destination,
                int(Cost),
                TravelDate,
                TravelTime,
                Status,
            )
        )
    return Bookings


def load_Payments():
    Payments = []

    for Data in file_read(Payments_File):
        Data_Parts = Data.split("|")

        Payments.append(
            Payment(int(Data_Parts[0]), int(Data_Parts[1]), Data_Parts[2], Data_Parts[3], Data_Parts[4])
            )

    return Payments
