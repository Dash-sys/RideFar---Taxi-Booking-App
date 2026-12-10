# Classes for each object used by the app (Traveler, Driver, Admin, Destination, Booking, Payment)
# Every class has a "database_row" method which gives the values in the same order as the table's columns
# in storage_locations.py, and a "display_information" method which prints the object.

class base_User:
    #This is the base class from which the Traveler, Driver and Admin will inherit their values from

    def __init__(self, DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress):
        self.DisplayName = DisplayName # "Username" of the Account
        self.IDKey = IDKey #Password for the Account
        self.FirstName = FirstName
        self.LastName = LastName
        self.ContactNumber = ContactNumber
        self.EmailAddress = EmailAddress
        self.HomeAddress = HomeAddress
        self.LevelOfClearance = "Guest"

    def Identity_Check(self, IDKey):
        return self.IDKey == IDKey

    def extra_values(self):
        #The three values that only Drivers have (Permit ID, Vehicle Type, License Plate).
        #Everyone else saves empty text for them. The Driver class replaces this method.
        return ("", "", "")

    def database_row(self):
        #One row for the Accounts table (same order as the table's columns)
        return (self.LevelOfClearance, self.DisplayName, self.IDKey, self.FirstName, self.LastName,
                self.ContactNumber, self.EmailAddress, self.HomeAddress) + self.extra_values()

    def display_information(self):
        print(f"{self.LevelOfClearance}: {self.DisplayName} ({self.FirstName} {self.LastName})")
        print(f"   Contact: {self.ContactNumber} | {self.EmailAddress}")
        print(f"   Address: {self.HomeAddress}")


class Traveler(base_User):
    #This is the "Passenger" class which inherits the information from "base_User".

    def __init__(self, DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress):
        super().__init__(DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress)
        self.LevelOfClearance = "Traveler"


class Driver(base_User):
    #This is the "Driver" class. It has the same details as the Traveler plus the vehicle details.

    def __init__(self, DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress,
                 DriversPermitID, RegisteredVehicle, LicensePlate):
        super().__init__(DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress)
        self.LevelOfClearance = "Driver"
        self.DriversPermitID = DriversPermitID
        self.RegisteredVehicle = RegisteredVehicle
        # Vehicle Type (Car, SUV, etc)

        self.LicensePlate = LicensePlate

    def extra_values(self):
        return (self.DriversPermitID, self.RegisteredVehicle, self.LicensePlate)

    def display_information(self):
        super().display_information()
        print(f"   Driver's Permit ID: {self.DriversPermitID} | Vehicle: {self.RegisteredVehicle} ({self.LicensePlate})")


class Admin(base_User):
    #This is the Administrative Account's Class which has access to the Console.

    def __init__(self, DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress):
        super().__init__(DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress)
        self.LevelOfClearance = "Administrator"


class Destination:
    #A place that can be chosen as a pickup point or a destination, with the flat fare to travel there.

    def __init__(self, LocationName, CostOfTravel):
        self.LocationName = LocationName
        self.CostOfTravel = CostOfTravel
        # Only takes a Flat Amount/Value (whole number)

    def database_row(self):
        return (self.LocationName, self.CostOfTravel)

    def display_information(self):
        print(f"{self.LocationName} - ${self.CostOfTravel} TTD")


class Booking:
    #Class for the Bookings of both Driver and Traveler

    def __init__(self, Request_ID, Traveler_DisplayName, Driver_DisplayName, PickupLocation, Destination,
                 Cost, TravelDate, TravelTime, Booking_Status):
        self.Request_ID = Request_ID
        self.Traveler_DisplayName = Traveler_DisplayName
        self.Driver_DisplayName = Driver_DisplayName
        #This displays "None" if no Driver is assigned yet

        self.PickupLocation = PickupLocation
        self.Destination = Destination
        self.Cost = Cost
        self.TravelDate = TravelDate # YYYY-MM-DD
        self.TravelTime = TravelTime # HH:MM (24 hour)
        self.Booking_Status = Booking_Status
        #Pending, Assigned, Accepted, Completed or Cancelled

    def database_row(self):
        return (self.Request_ID, self.Traveler_DisplayName, self.Driver_DisplayName, self.PickupLocation,
                self.Destination, self.Cost, self.TravelDate, self.TravelTime, self.Booking_Status)

    def display_information(self):
        print(f"Booking #{self.Request_ID} for Traveler {self.Traveler_DisplayName} on {self.TravelDate} at {self.TravelTime}")
        print(f"   {self.PickupLocation} -> {self.Destination} | ${self.Cost} TTD")
        print(f"   Status: {self.Booking_Status} | Driver: {self.Driver_DisplayName}")


class Payment:
    #A payment for one Booking

    def __init__(self, Payment_ID, Request_ID, Amount, Method, Payment_Status):
        self.Payment_ID = Payment_ID
        self.Request_ID = Request_ID
        self.Amount = Amount
        self.Method = Method # Cash or Card
        self.Payment_Status = Payment_Status # Pending, Confirmed or Cancelled

    def database_row(self):
        return (self.Payment_ID, self.Request_ID, self.Amount, self.Method, self.Payment_Status)

    def display_information(self):
        print(f"Payment #{self.Payment_ID} for Booking #{self.Request_ID}: ${self.Amount} TTD by {self.Method} - {self.Payment_Status}")