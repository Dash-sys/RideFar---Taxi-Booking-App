#This is the Main Console App
#Run with | python3 main.py | in the console

from datetime import datetime

import storage_locations
from objects import Traveler, Driver, Admin, Vehicle_Details, Destination, Destination, Booking, Payment

#This loads everything from the text files created at once when the application starts
Accounts = storage_locations.load_Accounts()
Registered_Vehicles = storage_locations.load_RegisteredVehicles()
Destinations = storage_locations.load_Destinations()
Bookings = storage_locations.load_Bookings()
Payments = storage_locations.load_Payments()

Minimum_Password_Length = 4 # The minumum password length is 4 characters
Trip_Minutes = 60 # A trip lasts one hour (60 minutes)\

# ======================== Helper Section? ========================

def Ask_User(User_Prompt):
    User_Answer = input(User_Prompt).strip()
    return User_Answer.replace("|", "") # This is appearently the File Seperator so remove it...?

def Ask_User_Number(User_Prompt):
    #Returns a Whole number when prompted, otherwise has a fail-safe where it returns -1 if the user did not type one.
    User_Answer = Ask_User(User_Prompt)
    if User_Answer.isdigit():
        return int(User_Answer)
    return -1

def Ask_Yes(User_Prompt):
    return Ask_User(User_Prompt + " (yes/no): ").lower() == "yes"

def Ask_Date_Time():
    # This returns the date and the time as text or None if invalid.
    TravelDate = Ask_User("Date of travel (YYYY-MM-DD): ")
    TravelTime = Ask_User("Time of pickup (HH:MM, 24 hour format): ")
    try:
        When = datetime.strptime(TravelDate + " " + TravelTime, "%Y-%m-%d %H:%M")
    except ValueError:
        print("Invalid date or time. Please use YYYY-MM-DD and HH:MM")
        return None, None
    if When < datetime.now():
        print("The pickup time must be in the future.")
        return None, None
    return When.strftime("%Y-%m-%d"), When.strftime("%H:%M")

def Password_Error(IDKey):
    # This will return an error message if the password is invalid.
    if len(IDKey) < Minimum_Password_Length:
        return "Password needs to be at least 4 characters long. Try again"
    return ""

def Email_Error(EmailAddress):
    # This returns an error message if the email is invalid
    if "@" not in EmailAddress or "." not in EmailAddress:
        return "Invalid Email Address"
    for alias in Accounts:
        if alias.EmailAddress == EmailAddress:
            return "Email Address is already in use"
    return ""

def search_DisplayName(DisplayName):
    for alias in Accounts: # Use the word Alias here to not have "DisplayName" be constantly used. Could change to anything
        if alias.DisplayName.lower() == DisplayName.lower():
            return alias
    return None
#This returns a "None" value if it cannot find the DisplayName of the Account

def search_Booking(Request_ID):
    for ID in Bookings:
        if ID.Request_ID == Request_ID:
            return ID
    return None

def search_Payment(Payment_ID):
    for Pay in Payments:
        if Pay.Payment_ID == Payment_ID:
            return Pay
    return None

def search_Booking_Payment(Request_ID):
    # This looks for the current booking since a booking can have cancelled payments
    for Pay in Payments:
        if Pay.Request_ID == Request_ID and Pay.Payment_Status != "Cancelled":
            return Pay
    return None

def Time_in_Minutes(TravelTime):
    # This checks minutes since midnight
    return int(TravelTime[0:2]) * 60 + int(TravelTime[3:5])

def Driver_Free_Check(Driver, New_Request):
    # This compares the Driver's Assigned and accepted bookings on the same date
    for Other in Bookings:
        if Other.Driver_DisplayName != Driver.DisplayName:
            continue
        if Other.Booking_Status != "Assigned" and Other.Booking_Status != "Accepted":
            continue
        if not Other.TravelDate or not Other.TravelTime:
            continue
        if Other.TravelDate == New_Request.TravelDate:
            Gap = abs(Time_in_Minutes(Other.TravelTime) - Time_in_Minutes(New_Request.TravelTime))
            if Gap < Trip_Minutes:
                return False
    return True

def search_RegisteredVehicle(DisplayName):
    for Vehicle in Registered_Vehicles:
        if Vehicle.Owner == DisplayName:
                return Vehicle
    return None

def search_Destinations():
    print("\n ========= Destination Choices ==========")
    Destination_Number = 1

    for Destination in Destinations:
        print(str(Destination_Number) + ". ", end="")
        Destination.display_information()
        Destination_Number += 1

def Destination_Choice(User_Prompt):
    #This returns a Destination, or "None" if the selection was invalid.
    User_Selection = Ask_User_Number(User_Prompt)
    if User_Selection >= 1 and User_Selection <= len(Destinations):
        return Destinations[User_Selection - 1]
    return None

def Make_Payment(Request):
    print("\n ===== Payment =====")
    print(f"Amount Due: ${Request.Cost} TTD")
    Method = Ask_User("Payment Method (Cash/Card): ")
    Payment_ID = len(Payments) + 1
    NewPayment = Payment(Payment_ID, Request.Request_ID, Request.Cost, Method, "Paid")
    Payments.append(NewPayment)
    storage_locations.file_save(storage_locations.Payments_File, Payments)
    print("Payment recorded successfully.")

# ======================== Section for Logging in and Registering Accounts ========================


def Account_Login():
    DisplayName = Ask_User("Username: ")
    IDKey = Ask_User("Password: ")
    Account = search_DisplayName(DisplayName)
    if Account is not None and Account.Identity_Check(IDKey):
        print(f"Welcome back {Account.DisplayName}. How are you doing today?")
        return Account
    print("Wrong Username or Password detected. Please check your credentials carefully.")
    return None

def New_Traveler():
    print("\n ========== Register to become a Traveler ==========")
    DisplayName = Ask_User("What will your Username be: ")
    if DisplayName == "" or search_DisplayName(DisplayName) is not None:
        print("That Username is already in use or you have entered a blank Username. Please try again.")
        return
    IDKey = Ask_User("What will your Password be (Minimum 4 Characters length): ")
    Error = Password_Error(IDKey)
    if Error != "":
        print(Error)
        return
    FirstName = Ask_User("What is your First Name: ")
    LastName = Ask_User("What is your Last Name: ")
    ContactNumber = Ask_User("What is your Contact Number: ")
    HomeAddress = Ask_User("What is your Home Address?: ")
    EmailAddress = Ask_User("What is your Email Address?: ").lower()
    if FirstName == "" or LastName == "" or ContactNumber == "" or HomeAddress == "":
        print("Every field must be filled in.")
        return
    Mail_Error = Email_Error(EmailAddress)
    if Mail_Error != "":
        print(Mail_Error)
        return
    PreferedVehicle = Ask_User("What is your Prefered Vehicle (Type N for No Preference): ")
    if PreferedVehicle == "N" or "n":
        PreferedVehicle = "No Preference"
    EmailAddress = Ask_User("What is your Email Address (Optional): ")
    if EmailAddress == "":
        EmailAddress = "Not Given"

    Accounts.append(Traveler(DisplayName, IDKey, FirstName, LastName, ContactNumber, PreferedVehicle, EmailAddress, HomeAddress))
    storage_locations.file_save(storage_locations.Accounts_File, Accounts)
    print("Account has been created successfully. You may now try to Login.")

# Why does the University want only the Admin to be able to assign new drivers... To prevent just anyone from becoming a driver probably. Exclusive role, but not as exclusive as Admin.

def Change_Password(Account):
    # This will return True if the password was changed. The user will be logged out so that they can login with the new password
    if not Account.Identity_Check(Ask_User("What is your current password?: ")):
        print("Wrong Password!")
        return False
    New_IDKey = Ask_User("Enter your new password: ")
    Confirm_IDKey = Ask_User("Confirm your new password: ")
    if New_IDKey != Confirm_IDKey:
        print("Passwords Do Not Match")
        return False
    Error = Password_Error(New_IDKey)
    if Error != "":
        print(Error)
        return False
    Account.IDKey = New_IDKey
    storage_locations.file_save(storage_locations.Accounts_File, Accounts)
    print("Password changed. Please log in again.")
    return True
# ======================== Traveler/Passenger Information Pages ========================


def new_Request(Traveler):
    search_Destinations()
    Pickup_Location = Destination_Choice("What is the Pickup Location's Number: ")
    Destination = Destination_Choice("What is the Destination's Number: ")
    if Pickup_Location is None or Destination is None:
        print("Invalid Selection made. Please retry again.")
        return
    if Pickup_Location.LocationName == Destination.LocationName:
        print("Pickup Location and your Destination cannot be the same.")
        return
    TravelDate, TravelTime = Ask_Date_Time()
    if TravelDate is None:
        return

    Request_ID = len(Bookings) + 1
    Request = Booking(Request_ID, Traveler.DisplayName, "None", Pickup_Location.LocationName, Destination.LocationName, Destination.CostOfTravel, TravelDate, TravelTime, "Pending")
    print("\n ============ Review Your Booking ============")
    Request.display_information()
    if not Ask_Yes("Save this Booking?"):
        print("Booking removed. Nothing was saved.")
        return
    Bookings.append(Request)
    storage_locations.file_save(storage_locations.Bookings_File, Bookings)
    print("Your Booking Request has been made!")
    if Ask_Yes("Would you like to make the payment now?"):
        Make_Payment(Request)
    print("The Admin will assign a Driver.")
    #Really need to change "Bookings" to something more personalized later, it's getting confusing to keep up with which correlates to what.

def view_Traveler_Requests(Traveler):
    print("\n ========== Your Requests Made ==========")
    Found = False
    for Request in Bookings:
        if Request.Traveler_DisplayName == Traveler.DisplayName:
            Request.display_information()
            Found = True
    if not Found:
        print("You have no Requests yet.")

def cancel_Requests(Traveler):
    view_Traveler_Requests(Traveler)
    Request = search_Booking(
        Ask_User_Number("Which Request would you like to cancel (Enter a number like 1 if it is the first request, 2 if it is the second, etc.): ")
    )
    if Request is None or Request.Traveler_DisplayName != Traveler.DisplayName:
        print("This Request was not found.")
        return
    if Request.Booking_Status == "Completed" or Request.Booking_Status == "Cancelled":
        print(f"A {Request.Booking_Status} Request cannot be cancelled.")
        return
    if not Ask_Yes("Do you want to CANCEL this Request?"):
        return
    Request.Booking_Status = "Cancelled"
    storage_locations.file_save(storage_locations.Bookings_File, Bookings)
    Pay = search_Booking_Payment(Request.Request_ID)
    if Pay is not None:
        Pay.Payment_Status = "Cancelled"
        storage_locations.file_save(storage_locations.Payments_File, Payments)
    print("Your Request has been Cancelled.")

def Traveler_Menu(Traveler):
    while True:
        print("\n ========== Traveler Menu ==========")
        print("1. View Destinations and their Costs")
        print("2. Make a Booking")
        print("3. My Current Requests")
        print("4. Cancel a Request")
        print("5. Change Password")
        print("6. Log Out")
        User_Selection = Ask_User("Choose a selection: ")
        if User_Selection == "1":
            search_Destinations()
        elif User_Selection == "2":
            new_Request(Traveler)
        elif User_Selection == "3":
            view_Traveler_Requests(Traveler)
        elif User_Selection == "4":
            cancel_Requests(Traveler)
        elif User_Selection == "5":
            if Change_Password(Traveler):
                return
        elif User_Selection == "6":
            return
        else:
            print("This is not a valid option.")


# ======================== Driver Page Information ========================


def view_RegisteredVehicle(Driver):
    RegisteredVehicle = search_RegisteredVehicle(Driver.DisplayName)
    if RegisteredVehicle is None:
        print("No Vehicle has been registered yet.")
    else:
        RegisteredVehicle.display_information()
    return RegisteredVehicle

def view_Pending_Requests():
    print("\n ========== These are the currently Pending Requests made ==========")
    for Request in Bookings:
        if Request.Booking_Status == "Pending":
            Request.display_information()

def view_Pending_Bookings(): #?????????????????????????????????????????????????????????????????
    print("\n ===== Pending Bookings =====")
    for Request in Bookings:
        if Request.Booking_Status == "Pending":
            Request.display_information()

def Request_Accept(Driver):
    if search_RegisteredVehicle(Driver.DisplayName) is None:
        print("You will need to register a Vehicle first before you can accept Requests.")
        return
    view_Pending_Requests()
    Request = search_Booking(Ask_User_Number("Which Booking Number will you accept: "))
    if Request is None or Request.Booking_Status != "Pending":
        print("This selected Request is invalid or no longer Pending.")
        return
    Request.Booking_Status = "Accepted"
    Request.Driver_DisplayName = Driver.DisplayName
    storage_locations.file_save(storage_locations.Bookings_File, Bookings)
    print("This Request has been Accepted.")

def view_Driver_Bookings(Driver):
    print("\n ========== Your Bookings ==========")
    for Request in Bookings:
        if Request.Driver_DisplayName == Driver.DisplayName:
            Request.display_information()

def Request_Completion(Driver):
    view_Driver_Bookings(Driver)
    Request = search_Booking(Ask_User_Number("Which Booking would you like to designate as completed: "))
    if Request is None or Request.Driver_DisplayName != Driver.DisplayName or Request.Booking_Status != "Assigned":
        print("This selection is not one of your Accepted Bookings.")
        return
    Request.Booking_Status = "Completed"
    storage_locations.file_save(storage_locations.Bookings_File, Bookings)
    print("Trip has been completed. Please be sure to collect your money." + " Amount earned: " + str(Request.CostOfTravel) + "TTD.")

def Driver_Menu(Driver):
    while True:
        print("\n ========== Driver's Menu ==========")
        print("1. My Registered Vehicle")
        print("2. My Assigned Bookings")
        print("3. Complete a Request")
        print("4. Change Password")
        print("5. Log Out")
        User_Selection = Ask_User("Which selection would you like to make: ")
        if User_Selection == "1":
            view_RegisteredVehicle(Driver)
        elif User_Selection == "2":
            view_Driver_Bookings(Driver)
        elif User_Selection == "3":
            Request_Completion(Driver)
        elif User_Selection == "4":
            if Change_Password(Driver):
                return
        elif User_Selection == "5":
            return
        else:
            print("Invalid Selection has been made")


# ======================== Admin Page Information ========================


def view_Accounts():
    print("\n ========== Accounts Created ==========")
    for Account in Accounts:
        Account.display_information()

def new_Driver():
    print("\n ========== Register to become a Driver ==========")
    DisplayName = Ask_User("What will your Username be: ")
    if DisplayName == "" or search_DisplayName(DisplayName) is not None:
        print("That Username is already in use or you have entered a blank Username. Please try again.")
        return
    IDKey = Ask_User("What will your Password be (Minimum 4 Characters length): ")
    if IDKey == "" or len(IDKey) < 4:
        print("Your Password needs to be at least 4 Characters long and cannot be left blank either.")
        return
    FirstName = Ask_User("What is your First Name: ")
    LastName = Ask_User("What is your Last Name: ")
    ContactNumber = Ask_User("What is your Contact Number: ")
    DriversPermitID = Ask_User("What is your Driver's Permit ID Number: ")
    if DriversPermitID == "":
        print("You cannot have a blank ID number for your Driver's Permit")
    RegisteredVehicle = Ask_User("What Vehicle type will you be operating: ")
    LicensePlate = Ask_User("What is the License Plate issued to your Vehicle: ").upper() #Upper makes the Letters Capitalized.
    if LicensePlate == "":
        print("Your License Plate cannot be left blank.")
        return
    EmailAddress = Ask_User("What is your Email Address (Optional): ")

    Accounts.append(Driver(DisplayName, IDKey, FirstName, LastName, ContactNumber, DriversPermitID, RegisteredVehicle, LicensePlate, EmailAddress))
    storage_locations.file_save(storage_locations.Accounts_File, Accounts)
    print("Your Driver Information has been successfully added. Welcome to the Team~")

def view_Driver_Vehicles():
    print("\n ========== Registered Vehicles ==========")
    for Vehicle in Registered_Vehicles:
        Vehicle.display_information()

def new_Vehicle():
    print("\n ========== Vehicle Registration ==========")
    #Did not realize that the License Plate being Unique for this section is why it was included in another Class...
    Model = Ask_User("What is the Vehicle Model (e.g. Porsche 911 Spyder): ")
    Manufacturer = Ask_User("Who was the Vehicle made by: ")
    Capacity = Ask_User_Number("How many seats does the Vehicle have: ")
    Owner = Ask_User("Who is this Vehicle registered under (Driver's Username): ")

    Driver = search_DisplayName(Owner)
    if Capacity < 1:
        print("This Vehicle's Capacity is not Valid")
        return
    if Driver is None or Driver.LevelOfClearance != "Driver":
        print("There is no Driver with said Username")
        return
    if search_RegisteredVehicle(Driver.DisplayName) is not None:
        print("That Driver already has a Registered Vehicle.")
        return

    Registered_Vehicles.append(Vehicle_Details(Model, Manufacturer, Capacity, Owner))
    storage_locations.file_save(storage_locations.Details_File, Registered_Vehicles)
    print("This Vehicle has been successfully registered.")

def new_Destination():
    print("\n ========== New Destination ==========")
    Location_Name = Ask_User("What is the Destination's Name: ")
    CostOfTravel = Ask_User_Number("What is the Cost of traveling to this Destination: ")
    if Location_Name == "" or CostOfTravel < 1:
        print("The fields you have entered are invalid")
        return
    for EndPoint in Destinations:
        if EndPoint.LocationName.lower() == Location_Name.lower():
            print("This Destination already exists. Please enter another Destination.")
            return

    Destinations.append(Destination(Location_Name, CostOfTravel))
    storage_locations.file_save(storage_locations.Destinations_File, Destinations)
    print("A New Destination has been added.")

def view_all_Requests():
    print("\n ========== All Requests/Bookings ==========")
    for Request in Bookings:
        Request.display_information()

def assign_Driver(): 
    view_Pending_Bookings()
    Request = search_Booking(Ask_User_Number("Enter booking number: "))
    if Request is None:
        print("Booking not found.")
        return
    Driver_Name = Ask_User("Enter driver's username: ")
    Driver = search_DisplayName(Driver_Name)
    if Driver is None:
        print("Driver not found.")
        return
    if Driver.LevelOfClearance != "Driver":
        print("This account is not a driver.")
        return
    if not Driver_Free_Check(Driver,Request):
        print("Driver is occupied during this time.")
        return
    Request.Driver_DisplayName = Driver.DisplayName
    Request.Booking_Status = "Assigned"

    storage_locations.file_save(storage_locations.Bookings_File,Bookings)
    print("Driver assigned successfully.")

def Admin_Menu(Admin):
    while True:
        print("\n ========== Administrator Menu ==========")
        print("1. View all Accounts")
        print("2. Add a new Driver")
        print("3. View all Registered Vehicles")
        print("4. Add a new Vehicle")
        print("5. View all Destinations")
        print("6. Add a new Destination")
        print("7. View all Requests")
        print("8. Assign Driver to Booking")
        print("9. Change Password")
        print("10. Log Out")
        User_Selection = Ask_User("What selection would you like to make: ")
        if User_Selection == "1":
            view_Accounts()
        elif User_Selection == "2":
            new_Driver()
        elif User_Selection == "3":
            view_Driver_Vehicles()
        elif User_Selection == "4":
            new_Vehicle()
        elif User_Selection == "5":
            search_Destinations()
        elif User_Selection == "6":
            new_Destination()
        elif User_Selection == "7":
            view_all_Requests()
        elif User_Selection == "8":
            assign_Driver()
        elif User_Selection == "9":
            if Change_Password(Admin):
                return
        elif User_Selection == "10":
            return
        else:
            print("An Invalid Selection was made.")


# ======================== Application Startup ========================


def startup():
    while True:
        print("\n ========== Test Variant v.1 ==========")
        print("1. Log In")
        print("2. Register as a New Traveler")
        print("3. Exit")
        User_Selection = Ask_User("What selection would you like to make: ")
        if User_Selection == "1":
            Account = Account_Login()
            if Account is not None:
                #This section decides which Menu they get access to depending on the Account's Clearance
                if Account.LevelOfClearance == "Traveler":
                    Traveler_Menu(Account)
                elif Account.LevelOfClearance == "Driver":
                    Driver_Menu(Account)
                elif Account.LevelOfClearance == "Administrator":
                    Admin_Menu(Account)
        elif User_Selection == "2":
            New_Traveler()
        elif User_Selection == "3":
            print("Goodbye~")
            return
        else:
            print("An Invalid selection was made.")

if __name__ == "__main__":
    startup()

