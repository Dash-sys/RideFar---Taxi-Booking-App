# Temp Code to create the Classes for each Object to be used

class base_User:
    #This is the base class from which the Traveler, Driver and Admin will inherit their values from

    def __init__(self, DisplayName, IDKey, FirstName, LastName, ContactNumber, Email):
        self.DisplayName = DisplayName # "Username" of the Account
        self.IDKey = IDKey #Password for the Account
        self.FirstName = FirstName
        self.LastName = LastName
        self.ContactNumber = ContactNumber # Added Contact Number
        self.EmailAddress = Email # Added Email
        self.LevelOfClearance = "Guest"

    def Identity_Check(self, IDKey):
        return self.IDKey == IDKey

    def additional_values(): # These are essentially placeholders for the three values that only drivers have:
        return ("", "", "")  # (Permit ID, Vehicle Type, License Plate)

    def file_write(self):
        #This writes the Data to the corresponding File
        return self.LevelOfClearance + "|" + self.DisplayName + "|" + self.IDKey + "|" + self.FirstName + "|" + self.LastName

    def display_information(self):
        print(f"This is your Account's Information: {self.DisplayName} ({self.FirstName} {self.LastName}) is a '{self.LevelOfClearance}'.")


class Traveler(base_User):
    #This is the "Passenger" class which inherits the information from "base_User" but gives you extra information for booking.

    def __init__(self, DisplayName, IDKey, FirstName, LastName, ContactNumber, PreferedVehicle, EmailAddress):
        super().__init__(DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress)  
        self.PreferedVehicle = PreferedVehicle  # The Traveler's prefered Vehicle Type (Car, SUV, etc)    
        self.LevelOfClearance = "Traveler"
        
    def file_write(self):
        return super().file_write() + "|" + self.PreferedVehicle + "|" + self.ContactNumber + "|" + self.EmailAddress

    def display_information(self):
        super().display_information()
        print(f"\nYour Contact Information is: {self.ContactNumber} | {self.EmailAddress} \nYour Prefered method of Travel is via {self.PreferedVehicle}")


class Driver(base_User):
    #This is the "Driver" class which does the same as the Traveler Class.

    def __init__(self, DisplayName, IDKey, FirstName, LastName, ContactNumber, DriversPermitID, RegisteredVehicle, LicensePlate, EmailAddress):
        super().__init__(DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress)
        self.LevelOfClearance = "Driver"
        self.RegisteredVehicle = RegisteredVehicle
        # Vehicle Type (Car, SUV, etc)

        self.DriversPermitID = DriversPermitID
        self.LicensePlate = LicensePlate

    def extra_values(self):
        return(self.DriversPermitID, self.RegisteredVehicle, self.LicensePlate)

    def file_write(self):
        return super().file_write() + "|" + self.RegisteredVehicle + "|" + self.DriversPermitID + "|" + self.LicensePlate + "|" + self.ContactNumber + "|" + self.EmailAddress

    def display_information(self):
        super().display_information()
        print(f"Driver's Permit ID Number is {self.DriversPermitID} \nRegistered Vehicle is a {self.RegisteredVehicle}({self.LicensePlate}) \nYour Contact Information is: {self.ContactNumber} | {self.EmailAddress}")


class Admin(base_User):
    #This is the Administrative Account's Class which has access to the Console.

    def __init__(self, DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress): # , EmailAddress):
        super().__init__(DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress)
        self.LevelOfClearance = "Administrator"
        # self.EmailAddress = EmailAddress
        # This section kept giving errors when trying to load the Administrator's data later into the code but I didn't take the time to figure it out.
    
class Vehicle_Details:
    #The Specifications of the Registered Vehicle under each "Driver"

    def __init__(self, Model, Manufacturer, Capacity, Owner):
        self.Model = Model
        # Exact Model/Make of the Vehicle
        
        self.Manufacturer = Manufacturer 
        # Vehicle Brand/Producer

        self.Capacity = Capacity
        self.Owner = Owner

    def file_write(self):
        #Why exactly is this in brackets....? To use the "str" conversion for Capacity's Value to String?
        return (self.Manufacturer + "|" + self.Model + "|" + str(self.Capacity) + "|" + "VehicleOwner: " + self.Owner)

    def display_information(self):
        #Not sure if the String Conversion of Capacity will work here since not sure how to do it in the F-String statement
        Seats = str(self.Capacity)
        print(f"{self.Owner} has a {self.Manufacturer} {self.Model} with a capacity of {Seats} seats.")


class Destination:
    #Would want to split this between "Prologue(Pickup Point)" and "Epilogue(End Point)" later on?

    def __init__(self, LocationName, CostOfTravel):
        self.LocationName = LocationName
        self.CostOfTravel = CostOfTravel
        # Only takes a Flat Amount/Value

    def file_write(self):
        return self.LocationName + "|" + str(self.CostOfTravel)

    def display_information(self):
        Price = str(self.CostOfTravel)
        print(f"To travel to {self.LocationName}, it will cost ${Price} in TTD currency")

class Booking:
    #Class for the Bookings of both Driver and Traveler

    def __init__(self, Request_ID, Traveler_DisplayName, Driver_DisplayName, PickupLocation, Destination, Cost, TravelDate, TravelTime, Booking_Status):
        self.Request_ID = Request_ID
        self.Traveler_DisplayName = Traveler_DisplayName
        self.Driver_DisplayName = Driver_DisplayName
        #This should display "none" if no Driver is assigned yet

        self.PickupLocation = PickupLocation
        self.Destination = Destination
        self.Cost = Cost
        self.TravelDate = TravelDate # Added a date for the booking (YYYY-MM-DD)
        self.TravelTime = TravelTime # Added a time for the booking in 24 hour format (HH:MM)
        self.Booking_Status = Booking_Status
        #Whetther or not the Booking has been accepted,completed,pending or cancelled.

    def file_write(self):
        return "|".join((
            str(self.Request_ID),
            self.Traveler_DisplayName,
            self.Driver_DisplayName,
            self.PickupLocation,
            self.Destination,
            str(self.Cost),
            self.TravelDate,
            self.TravelTime,
            self.Booking_Status,
        ))

    def display_information(self):
        Request_Number = str(self.Request_ID)
        Travel_Cost = str(self.Cost)
        print(f"Booking #{Request_Number} for Traveler {self.Traveler_DisplayName} \nThe Pickup Location will be at: {self.PickupLocation} \nThe Dropoff Location will be at: {self.Destination} \nThe Travel Cost will come up to ${Travel_Cost}TTD \nIt is currently {self.Booking_Status} with the assigned Driver being {self.Driver_DisplayName}")

class Payment:
    # Added a payment for each booking

    def __init__(self, Payment_ID, Request_ID, Amount, Method, Payment_Status):
        self.Payment_ID = Payment_ID
        self.Request_ID = Request_ID
        self.Amount = Amount
        self.Method = Method
        self.Payment_Status = Payment_Status

def file_write(self):
    return "|".join((
        str(self.Payment_ID), str(self.Request_ID), str(self.Amount), self.Method, self.Payment_Status))

def display_information(self):
    print(f"Payment #{self.Payment_ID} for Booking #{self.Request_ID}: ${self.Amount} TTD by {self.Method} - {self.Payment_Status}")