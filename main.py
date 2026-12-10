#This is the Main Console App
#Run with | python3 main.py | in the console

from datetime import datetime

import storage_locations
from objects import Traveler, Driver, Admin, Destination, Booking, Payment

#This loads everything from the database at once when the application starts
Accounts = storage_locations.load_Accounts()
Destinations = storage_locations.load_Destinations()
Bookings = storage_locations.load_Bookings()
Payments = storage_locations.load_Payments()

Minimum_Password_Length = 4
Trip_Minutes = 60 # a trip counts as lasting one hour when checking if a Driver is free


# ======================== Helper Section ========================


def Ask_User(User_Prompt):
    return input(User_Prompt).strip()

def Ask_User_Number(User_Prompt):
    #Returns a Whole number when prompted, otherwise has a fail-safe where it returns -1 if the user did not type one.
    User_Answer = Ask_User(User_Prompt)
    if User_Answer.isdigit():
        return int(User_Answer)
    return -1

def Ask_Yes(User_Prompt):
    return Ask_User(User_Prompt + " (yes/no): ").lower() == "yes"

def Ask_Date_Time():
    #Returns the date and the time as text, or None and None if they are not valid.
    TravelDate = Ask_User("Date of travel (YYYY-MM-DD): ")
    TravelTime = Ask_User("Time of pickup (HH:MM, 24 hour): ")
    try:
        When = datetime.strptime(TravelDate + " " + TravelTime, "%Y-%m-%d %H:%M")
    except ValueError:
        print("Invalid date or time. Please use YYYY-MM-DD and HH:MM.")
        return None, None
    if When < datetime.now():
        print("The pickup time must be in the future.")
        return None, None
    return When.strftime("%Y-%m-%d"), When.strftime("%H:%M")

def Password_Problem(IDKey):
    #Returns a message if the password is not allowed, or "" if it is fine
    if len(IDKey) < Minimum_Password_Length:
        return f"Your Password needs to be at least {Minimum_Password_Length} Characters long."
    return ""

def Email_Problem(EmailAddress):
    #Returns a message if the email is not usable, or "" if it is fine
    if "@" not in EmailAddress or "." not in EmailAddress:
        return "That is not a valid Email Address."
    for Alias in Accounts:
        if Alias.EmailAddress == EmailAddress:
            return "That Email Address is already in use."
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
    #A Booking can have old Cancelled payments, so this only looks for the current one
    for Pay in Payments:
        if Pay.Request_ID == Request_ID and Pay.Payment_Status != "Cancelled":
            return Pay
    return None

def Minutes_Of_Day(TravelTime):
    #"09:30" becomes 570 (minutes since midnight)
    return int(TravelTime[0:2]) * 60 + int(TravelTime[3:5])

def Driver_Is_Free(Driver, New_Request):
    #Only compares the Driver's Assigned/Accepted trips on the same date
    for Other in Bookings:
        if Other.Driver_DisplayName != Driver.DisplayName:
            continue
        if Other.Booking_Status != "Assigned" and Other.Booking_Status != "Accepted":
            continue
        if Other.TravelDate == New_Request.TravelDate:
            Gap = abs(Minutes_Of_Day(Other.TravelTime) - Minutes_Of_Day(New_Request.TravelTime))
            if Gap < Trip_Minutes:
                return False
    return True

def search_Destinations():
    print("\n ========= Destination Choices ==========")
    Destination_Number = 1
    for Place in Destinations:
        print(str(Destination_Number) + ". ", end="") #end="" keeps the next print on the same line
        Place.display_information()
        Destination_Number = Destination_Number + 1

def Destination_Choice(User_Prompt):
    #This returns a Destination, or "None" if the selection was invalid.
    User_Selection = Ask_User_Number(User_Prompt)
    if User_Selection >= 1 and User_Selection <= len(Destinations):
        return Destinations[User_Selection - 1]
    return None

def create_Starting_Data():
    #Only runs when the tables are empty (the first time the app is used)
    if len(Accounts) == 0:
        Accounts.append(Admin("admin", "admin123", "System", "Administrator", "-", "admin@taxi.com", "-"))
        storage_locations.file_save(storage_locations.Accounts_File, Accounts)
        print("First run: Admin account created (Username: admin | Password: admin123).")
    if len(Destinations) == 0:
        #Sample fares only - the Admin can add more Destinations
        Destinations.append(Destination("Mayaro", 40))
        Destinations.append(Destination("Rio Claro", 30))
        Destinations.append(Destination("Guayaguayare", 50))
        Destinations.append(Destination("San Fernando", 120))
        Destinations.append(Destination("Port of Spain", 250))
        storage_locations.file_save(storage_locations.Destinations_File, Destinations)


# ======================== Section for Logging in, Registering and Passwords ========================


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
    IDKey = Ask_User(f"What will your Password be (Minimum {Minimum_Password_Length} Characters length): ")
    Problem = Password_Problem(IDKey)
    if Problem != "":
        print(Problem)
        return
    FirstName = Ask_User("What is your First Name: ")
    LastName = Ask_User("What is your Last Name: ")
    ContactNumber = Ask_User("What is your Contact Number: ")
    HomeAddress = Ask_User("What is your Home Address: ")
    EmailAddress = Ask_User("What is your Email Address: ").lower()
    if FirstName == "" or LastName == "" or ContactNumber == "" or HomeAddress == "":
        print("Every field must be filled in.")
        return
    Problem = Email_Problem(EmailAddress)
    if Problem != "":
        print(Problem)
        return

    Accounts.append(Traveler(DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress))
    storage_locations.file_save(storage_locations.Accounts_File, Accounts)
    print("Account has been created successfully. You may now try to Login.")

def Change_Password(Account):
    #Returns True if the password was changed (the menus then log the user out so they log in with the new one)
    if not Account.Identity_Check(Ask_User("Current Password: ")):
        print("Wrong Password.")
        return False
    New_IDKey = Ask_User("New Password: ")
    Problem = Password_Problem(New_IDKey)
    if Problem != "":
        print(Problem)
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
    Request = Booking(Request_ID, Traveler.DisplayName, "None", Pickup_Location.LocationName,
                      Destination.LocationName, Destination.CostOfTravel, TravelDate, TravelTime, "Pending")
    print("\n ========== Review your Booking ==========")
    Request.display_information()
    if not Ask_Yes("Save this Booking?"):
        print("Booking removed. Nothing was saved.")
        return
    Bookings.append(Request)
    storage_locations.file_save(storage_locations.Bookings_File, Bookings)
    print("Your Booking Request has been made! The Admin will assign a Driver.")
    new_Payment(Request) # next step: pay for it (this can be skipped)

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
    Request = search_Booking(Ask_User_Number("Which Request would you like to cancel: "))
    if Request is None or Request.Traveler_DisplayName != Traveler.DisplayName:
        print("This Request was not found.")
        return
    if Request.Booking_Status == "Completed" or Request.Booking_Status == "Cancelled":
        print(f"A {Request.Booking_Status} Request cannot be cancelled.")
        return
    if not Ask_Yes("Cancel this Request?"):
        return
    Request.Booking_Status = "Cancelled"
    storage_locations.file_save(storage_locations.Bookings_File, Bookings)
    Pay = search_Booking_Payment(Request.Request_ID)
    if Pay is not None: #Its payment is cancelled too
        Pay.Payment_Status = "Cancelled"
        storage_locations.file_save(storage_locations.Payments_File, Payments)
    print("Your Request has been Cancelled.")

def new_Payment(Request):
    if Request.Booking_Status == "Cancelled":
        print("You cannot pay for a Cancelled Request.")
        return
    if search_Booking_Payment(Request.Request_ID) is not None:
        print("This Request already has a Payment.")
        return
    while True:
        print(f"\n ========== Make a Payment (${Request.Cost} TTD) ==========")
        print("1. Cash")
        print("2. Card")
        print("0. Pay Later")
        User_Selection = Ask_User("Payment method: ")
        if User_Selection == "1":
            Method = "Cash"
        elif User_Selection == "2":
            Method = "Card"
        elif User_Selection == "0":
            print("You can pay later from the Traveler Menu.")
            return
        else:
            print("This is not a valid option.")
            continue
        Pay = Payment(len(Payments) + 1, Request.Request_ID, Request.Cost, Method, "Pending")
        Payments.append(Pay)
        storage_locations.file_save(storage_locations.Payments_File, Payments)
        review_Payment(Pay)
        if Pay.Payment_Status != "Cancelled":
            return #Confirmed, or left Pending to decide later
        #A Cancelled payment goes back to "Make a Payment" (the loop repeats)

def review_Payment(Pay):
    print("\n ========== Review your Payment ==========")
    Pay.display_information()
    print("1. Confirm Payment")
    print("2. Cancel Payment")
    print("0. Decide Later")
    User_Selection = Ask_User("Choose a selection: ")
    if User_Selection == "1":
        Pay.Payment_Status = "Confirmed"
        print("Payment confirmed.")
    elif User_Selection == "2":
        Pay.Payment_Status = "Cancelled"
        print("Payment cancelled.")
    storage_locations.file_save(storage_locations.Payments_File, Payments)

def make_Payment(Traveler):
    view_Traveler_Requests(Traveler)
    Request = search_Booking(Ask_User_Number("Which Request would you like to pay for: "))
    if Request is None or Request.Traveler_DisplayName != Traveler.DisplayName:
        print("This Request was not found.")
        return
    new_Payment(Request)

def view_Traveler_Payments(Traveler):
    print("\n ========== Your Payments ==========")
    Found = False
    for Pay in Payments:
        Request = search_Booking(Pay.Request_ID)
        if Request is not None and Request.Traveler_DisplayName == Traveler.DisplayName:
            Pay.display_information()
            Found = True
    if not Found:
        print("You have no Payments yet.")
        return
    Pay = search_Payment(Ask_User_Number("Payment number to confirm or cancel (0 to go back): "))
    if Pay is None:
        return
    Request = search_Booking(Pay.Request_ID)
    if Request.Traveler_DisplayName != Traveler.DisplayName or Pay.Payment_Status != "Pending":
        print("That is not one of your Pending Payments.")
        return
    review_Payment(Pay)

def Traveler_Menu(Traveler):
    while True:
        print("\n ========== Traveler Menu ==========")
        print("1. View Destinations and their Costs")
        print("2. Make a Booking")
        print("3. My Current Requests")
        print("4. Cancel a Request")
        print("5. Make a Payment")
        print("6. My Payments")
        print("7. Change Password")
        print("8. Log Out")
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
            make_Payment(Traveler)
        elif User_Selection == "6":
            view_Traveler_Payments(Traveler)
        elif User_Selection == "7":
            if Change_Password(Traveler):
                return #Back to the start screen to log in again
        elif User_Selection == "8":
            return
        else:
            print("This is not a valid option.")


# ======================== Driver Page Information ========================


def view_Booking_Payment(Request):
    Pay = search_Booking_Payment(Request.Request_ID)
    if Pay is None:
        print("   No Payment has been made for this Booking yet.")
    else:
        print("   ", end="")
        Pay.display_information()

def view_Driver_Bookings(Driver):
    #Shows the Driver's Assigned and Accepted bookings. Returns how many are still waiting for an answer.
    print("\n ========== Your Bookings ==========")
    Found = False
    Waiting = 0
    for Request in Bookings:
        if Request.Driver_DisplayName != Driver.DisplayName:
            continue
        if Request.Booking_Status == "Assigned" or Request.Booking_Status == "Accepted":
            Request.display_information()
            Traveler = search_DisplayName(Request.Traveler_DisplayName)
            if Traveler is not None: #So the Driver can call the Traveler
                print(f"   Traveler: {Traveler.FirstName} {Traveler.LastName}, contact: {Traveler.ContactNumber}")
            Found = True
            if Request.Booking_Status == "Assigned":
                Waiting = Waiting + 1
    if not Found:
        print("No Bookings are assigned to you right now.")
    return Waiting

def view_Assigned_Requests(Driver):
    Waiting = view_Driver_Bookings(Driver)
    if Waiting == 0:
        return
    if Ask_Yes("\nAccept or reject a Booking now?"):
        Request_Answer(Driver)

def Request_Answer(Driver):
    Request = search_Booking(Ask_User_Number("Which Booking Number will you answer: "))
    if Request is None or Request.Driver_DisplayName != Driver.DisplayName or Request.Booking_Status != "Assigned":
        print("This Booking is not waiting for your answer.")
        return
    print("1. Accept")
    print("2. Reject")
    User_Selection = Ask_User("Choose a selection: ")
    if User_Selection == "1":
        Request.Booking_Status = "Accepted"
        storage_locations.file_save(storage_locations.Bookings_File, Bookings)
        print("This Request has been Accepted.")
        view_Booking_Payment(Request)
    elif User_Selection == "2":
        Request.Booking_Status = "Pending"
        Request.Driver_DisplayName = "None"
        storage_locations.file_save(storage_locations.Bookings_File, Bookings)
        print("Booking rejected. The Admin can now give it to another Driver.")
    else:
        print("This is not a valid option.")

def Request_Completion(Driver):
    view_Driver_Bookings(Driver)
    Request = search_Booking(Ask_User_Number("Which Booking would you like to designate as completed: "))
    if Request is None or Request.Driver_DisplayName != Driver.DisplayName or Request.Booking_Status != "Accepted":
        print("This selection is not one of your Accepted Bookings.")
        return
    Request.Booking_Status = "Completed"
    storage_locations.file_save(storage_locations.Bookings_File, Bookings)
    print(f"Trip has been completed. Fare: ${Request.Cost} TTD.")
    view_Booking_Payment(Request)

def view_Driver_Payments(Driver):
    print("\n ========== Payments for your Trips ==========")
    Found = False
    for Request in Bookings:
        if Request.Driver_DisplayName != Driver.DisplayName:
            continue
        if Request.Booking_Status == "Accepted" or Request.Booking_Status == "Completed":
            Request.display_information()
            view_Booking_Payment(Request)
            Found = True
    if not Found:
        print("You have no Accepted or Completed trips yet.")

def Driver_Menu(Driver):
    while True:
        print("\n ========== Driver's Menu ==========")
        print("1. My Details and Registered Vehicle")
        print("2. My Assigned Bookings (Accept or Reject)")
        print("3. Complete a Trip")
        print("4. View Payments")
        print("5. Change Password")
        print("6. Log Out")
        User_Selection = Ask_User("Which selection would you like to make: ")
        if User_Selection == "1":
            Driver.display_information()
        elif User_Selection == "2":
            view_Assigned_Requests(Driver)
        elif User_Selection == "3":
            Request_Completion(Driver)
        elif User_Selection == "4":
            view_Driver_Payments(Driver)
        elif User_Selection == "5":
            if Change_Password(Driver):
                return #Back to the start screen to log in again
        elif User_Selection == "6":
            return
        else:
            print("Invalid Selection has been made")


# ======================== Admin Page Information ========================


def view_Accounts():
    print("\n ========== Accounts Created ==========")
    for Account in Accounts:
        Account.display_information()

def view_Drivers():
    print("\n ========== Drivers ==========")
    for Account in Accounts:
        if Account.LevelOfClearance == "Driver":
            Account.display_information()

def new_Driver():
    #Drivers cannot register themselves, the Admin creates their Account
    print("\n ========== Add a new Driver ==========")
    DisplayName = Ask_User("What will the Driver's Username be: ")
    if DisplayName == "" or search_DisplayName(DisplayName) is not None:
        print("That Username is already in use or you have entered a blank Username. Please try again.")
        return
    IDKey = Ask_User(f"What will the starting Password be (Minimum {Minimum_Password_Length} Characters length): ")
    Problem = Password_Problem(IDKey)
    if Problem != "":
        print(Problem)
        return
    FirstName = Ask_User("What is the Driver's First Name: ")
    LastName = Ask_User("What is the Driver's Last Name: ")
    ContactNumber = Ask_User("What is the Driver's Contact Number: ")
    HomeAddress = Ask_User("What is the Driver's Home Address: ")
    EmailAddress = Ask_User("What is the Driver's Email Address: ").lower()
    DriversPermitID = Ask_User("What is the Driver's Permit ID Number: ")
    RegisteredVehicle = Ask_User("What Vehicle type will they be operating (Car, SUV, Van...): ")
    LicensePlate = Ask_User("What is the License Plate issued to the Vehicle: ").upper() #Upper makes the Letters Capitalized.
    if (FirstName == "" or LastName == "" or ContactNumber == "" or HomeAddress == ""
            or DriversPermitID == "" or RegisteredVehicle == "" or LicensePlate == ""):
        print("Every field must be filled in.")
        return
    Problem = Email_Problem(EmailAddress)
    if Problem != "":
        print(Problem)
        return
    for Alias in Accounts:
        if Alias.LevelOfClearance == "Driver" and Alias.LicensePlate == LicensePlate:
            print("A Driver with that License Plate already exists.")
            return

    Accounts.append(Driver(DisplayName, IDKey, FirstName, LastName, ContactNumber, EmailAddress, HomeAddress,
                           DriversPermitID, RegisteredVehicle, LicensePlate))
    storage_locations.file_save(storage_locations.Accounts_File, Accounts)
    print(f"Driver Account created. Give {FirstName} the Username and Password.")

def assign_Driver():
    print("\n ========== Bookings waiting for a Driver ==========")
    Waiting = 0
    for Request in Bookings:
        if Request.Booking_Status == "Pending":
            Request.display_information()
            Waiting = Waiting + 1
    if Waiting == 0:
        print("No Bookings are waiting for a Driver.")
        return

    Request = search_Booking(Ask_User_Number("Booking number to assign: "))
    if Request is None or Request.Booking_Status != "Pending":
        print("That is not a Pending Booking.")
        return
    while True:
        view_Drivers()
        DisplayName = Ask_User("Driver's Username (press Enter to go back): ")
        if DisplayName == "":
            return
        Chosen = search_DisplayName(DisplayName)
        if Chosen is None or Chosen.LevelOfClearance != "Driver":
            print("No Driver with that Username.")
        elif not Driver_Is_Free(Chosen, Request):
            #Busy: the loop repeats so the Admin can choose another Driver
            print(f"{Chosen.DisplayName} already has a trip within an hour of that time.")
        else:
            Request.Driver_DisplayName = Chosen.DisplayName
            Request.Booking_Status = "Assigned"
            storage_locations.file_save(storage_locations.Bookings_File, Bookings)
            print(f"Driver assigned. {Chosen.DisplayName} can now accept or reject it.")
            return

def new_Destination():
    print("\n ========== New Destination ==========")
    LocationName = Ask_User("What is the Destination's Name: ")
    CostOfTravel = Ask_User_Number("What is the Cost of traveling to this Destination: ")
    if LocationName == "" or CostOfTravel < 1:
        print("The fields you have entered are invalid")
        return
    for EndPoint in Destinations:
        if EndPoint.LocationName.lower() == LocationName.lower():
            print("This Destination already exists. Please enter another Destination.")
            return

    Destinations.append(Destination(LocationName, CostOfTravel))
    storage_locations.file_save(storage_locations.Destinations_File, Destinations)
    print("A New Destination has been added.")

def view_all_Requests():
    print("\n ========== All Requests/Bookings ==========")
    if len(Bookings) == 0:
        print("There are no Bookings yet.")
    for Request in Bookings:
        Request.display_information()

def view_all_Payments():
    print("\n ========== All Payments ==========")
    if len(Payments) == 0:
        print("There are no Payments yet.")
    for Pay in Payments:
        Pay.display_information()

def Admin_Menu(Admin):
    while True:
        print("\n ========== Administrator Menu ==========")
        print("1. View Pending Requests and Assign a Driver")
        print("2. View all Requests")
        print("3. Add a new Driver")
        print("4. View all Accounts")
        print("5. View all Destinations")
        print("6. Add a new Destination")
        print("7. View all Payments")
        print("8. Change Password")
        print("9. Log Out")
        User_Selection = Ask_User("What selection would you like to make: ")
        if User_Selection == "1":
            assign_Driver()
        elif User_Selection == "2":
            view_all_Requests()
        elif User_Selection == "3":
            new_Driver()
        elif User_Selection == "4":
            view_Accounts()
        elif User_Selection == "5":
            search_Destinations()
        elif User_Selection == "6":
            new_Destination()
        elif User_Selection == "7":
            view_all_Payments()
        elif User_Selection == "8":
            if Change_Password(Admin):
                return #Back to the start screen to log in again
        elif User_Selection == "9":
            return
        else:
            print("An Invalid Selection was made.")


# ======================== Application Startup ========================


def startup():
    create_Starting_Data()
    while True:
        print("\n ========== Taxi Booking System ==========")
        print("1. Log In")
        print("2. Create a New Traveler")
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