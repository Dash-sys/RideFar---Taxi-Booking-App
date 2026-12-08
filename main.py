# main.py - taxi booking console app
# Run with: python3 main.py
# Admin login the first time: admin@taxi.com / admin123

from datetime import datetime

import storage
from models import Customer, Driver, Admin, Destination, Booking, Payment

# everything is loaded from the text files once, when the app starts
users = storage.load_users()
destinations = storage.load_destinations()
bookings = storage.load_bookings()
payments = storage.load_payments()

TRIP_MINUTES = 60  # a trip counts as lasting one hour when checking overlaps


# ---------- small helpers ----------

def ask(prompt):
    answer = input(prompt).strip()
    return answer.replace("|", "/")  # | separates the fields in our files


def ask_number(prompt):
    # returns a whole number, or -1 if the user did not type one
    answer = ask(prompt)
    if answer.isdigit():
        return int(answer)
    return -1


def ask_yes(prompt):
    return ask(prompt + " (yes/no): ").lower() == "yes"


def ask_date_time():
    # returns the date and time as text, or None, None if they are not valid
    date = ask("Date (YYYY-MM-DD): ")
    time = ask("Time (HH:MM, 24-hour): ")
    try:
        when = datetime.strptime(date + " " + time, "%Y-%m-%d %H:%M")
    except ValueError:
        print("Invalid date or time. Use YYYY-MM-DD and HH:MM.")
        return None, None
    if when < datetime.now():
        print("The pickup must be in the future.")
        return None, None
    return when.strftime("%Y-%m-%d"), when.strftime("%H:%M")


def find_user(email):
    for user in users:
        if user.email == email:
            return user
    return None


def find_booking(booking_id):
    for booking in bookings:
        if booking.booking_id == booking_id:
            return booking
    return None


def find_payment(payment_id):
    for payment in payments:
        if payment.payment_id == payment_id:
            return payment
    return None


def find_payment_for_booking(booking_id):
    # a booking can have old cancelled payments, so only look for a live one
    for payment in payments:
        if payment.booking_id == booking_id and payment.status != "cancelled":
            return payment
    return None


def minutes(time):
    # "09:30" becomes 570 (minutes since midnight)
    return int(time[0:2]) * 60 + int(time[3:5])


def driver_is_free(driver, new_booking):
    # simple check: only compares trips on the same date
    for other in bookings:
        if other.driver_email != driver.email:
            continue
        if other.status != "assigned" and other.status != "accepted":
            continue
        if other.date == new_booking.date:
            gap = abs(minutes(other.time) - minutes(new_booking.time))
            if gap < TRIP_MINUTES:
                return False
    return True


def show_destinations():
    print("\n--- Destinations and fares ---")
    number = 1
    for destination in destinations:
        print(str(number) + ". ", end="")
        destination.show()
        number = number + 1


def choose_destination(prompt):
    # returns a Destination, or None if the choice was not valid
    choice = ask_number(prompt)
    if choice >= 1 and choice <= len(destinations):
        return destinations[choice - 1]
    return None


def create_starting_data():
    # runs only when the files are empty (the first time the app is used)
    if len(users) == 0:
        users.append(Admin("admin@taxi.com", "admin123", "Administrator", "-", "-"))
        storage.save_all(storage.USERS_FILE, users)
        print("First run: admin account created (admin@taxi.com / admin123).")
    if len(destinations) == 0:
        # sample fares only - the admin can add more destinations
        destinations.append(Destination("Mayaro", 40))
        destinations.append(Destination("Rio Claro", 30))
        destinations.append(Destination("Guayaguayare", 50))
        destinations.append(Destination("San Fernando", 120))
        destinations.append(Destination("Port of Spain", 250))
        storage.save_all(storage.DESTINATIONS_FILE, destinations)


# ---------- register and login ----------

def register():
    print("\n--- Register ---")
    print("1. Customer")
    print("2. Driver")
    choice = ask("Register as: ")
    if choice != "1" and choice != "2":
        print("Invalid choice.")
        return
    email = ask("Email: ").lower()
    if "@" not in email or "." not in email:
        print("Error: Invalid email address.")
        return
    if find_user(email) is not None:
        print("Email address already taken.")
        return
    name = ask("Full name: ")
    address = ask("Address: ")
    phone = ask("Phone number: ")
    password = ask("Password: ")
    if name == "" or address == "" or phone == "" or password == "":
        print("Error: Every field must be filled.")
        return
    if choice == "1":
        users.append(Customer(email, password, name, address, phone))
    else:
        users.append(Driver(email, password, name, address, phone))
    storage.save_all(storage.USERS_FILE, users)
    print("Account created. You can now log in.")


def login():
    email = ask("Email: ").lower()
    password = ask("Password: ")
    user = find_user(email)
    if user is not None and user.check_password(password):
        print("\nWelcome, " + user.name + "!")
        return user
    print("Wrong email or password.")
    return None


def change_password(user):
    # returns True if the password was changed (the menus then log the user out,
    # so they log in again with the new password)
    if not user.check_password(ask("Current password: ")):
        print("Wrong password.")
        return False
    new_password = ask("New password: ")
    if new_password == "":
        print("The password cannot be blank.")
        return False
    user.password = new_password
    storage.save_all(storage.USERS_FILE, users)
    print("Password changed. Please log in again.")
    return True


# ---------- customer: bookings ----------

def show_customer_bookings(customer):
    print("\n--- My bookings ---")
    found = False
    for booking in bookings:
        if booking.customer_email == customer.email:
            booking.show()
            found = True
    if not found:
        print("You have no bookings yet.")


def make_booking(customer):
    show_destinations()
    pickup = ask("\nPickup address: ")
    destination = choose_destination("Destination number: ")
    if pickup == "" or destination is None:
        print("Invalid pickup or destination.")
        return
    if pickup.lower() == destination.name.lower():
        print("Pickup and destination cannot be the same.")
        return
    date, time = ask_date_time()
    if date is None:
        return

    booking = Booking(len(bookings) + 1, customer.email, "none", pickup,
                      destination.name, destination.fare, date, time, "pending")
    print("\n--- Review your booking ---")
    booking.show()
    if not ask_yes("Save this booking?"):
        print("Booking removed. Nothing was saved.")
        return
    bookings.append(booking)
    storage.save_all(storage.BOOKINGS_FILE, bookings)
    print("Booking saved. An admin will assign a driver.")
    start_payment(booking)  # next step: make the payment (it can be skipped)


def cancel_booking(customer):
    show_customer_bookings(customer)
    booking = find_booking(ask_number("Booking number to cancel: "))
    if booking is None or booking.customer_email != customer.email:
        print("Booking not found.")
        return
    if booking.status == "completed" or booking.status == "cancelled":
        print("A " + booking.status + " booking cannot be cancelled.")
        return
    if not ask_yes("Cancel this booking?"):
        return
    booking.status = "cancelled"
    storage.save_all(storage.BOOKINGS_FILE, bookings)
    payment = find_payment_for_booking(booking.booking_id)
    if payment is not None:  # its payment is cancelled too
        payment.status = "cancelled"
        storage.save_all(storage.PAYMENTS_FILE, payments)
    print("Booking cancelled.")


# ---------- customer: payments ----------

def start_payment(booking):
    if booking.status == "cancelled":
        print("You cannot pay for a cancelled booking.")
        return
    if find_payment_for_booking(booking.booking_id) is not None:
        print("This booking already has a payment.")
        return
    while True:
        print("\n--- Make a payment (TT$" + str(booking.fare) + ") ---")
        print("1. Cash")
        print("2. Card")
        print("0. Pay later")
        choice = ask("Payment method: ")
        if choice == "1":
            method = "cash"
        elif choice == "2":
            method = "card"
        elif choice == "0":
            print("You can pay later from the customer menu.")
            return
        else:
            print("Invalid choice.")
            continue
        payment = Payment(len(payments) + 1, booking.booking_id, booking.fare,
                          method, "pending")
        payments.append(payment)
        storage.save_all(storage.PAYMENTS_FILE, payments)
        review_payment(payment)
        if payment.status != "cancelled":
            return  # confirmed, or left pending to decide later
        # a cancelled payment goes back to "Make a payment" (the loop repeats)


def review_payment(payment):
    print("\n--- Review your payment ---")
    payment.show()
    print("1. Confirm payment")
    print("2. Cancel payment")
    print("0. Decide later")
    choice = ask("Choose: ")
    if choice == "1":
        payment.status = "confirmed"
        print("Payment confirmed.")
    elif choice == "2":
        payment.status = "cancelled"
        print("Payment cancelled.")
    storage.save_all(storage.PAYMENTS_FILE, payments)


def make_payment(customer):
    show_customer_bookings(customer)
    booking = find_booking(ask_number("Booking number to pay for: "))
    if booking is None or booking.customer_email != customer.email:
        print("Booking not found.")
        return
    start_payment(booking)


def show_customer_payments(customer):
    print("\n--- My payments ---")
    found = False
    for payment in payments:
        booking = find_booking(payment.booking_id)
        if booking is not None and booking.customer_email == customer.email:
            payment.show()
            found = True
    if not found:
        print("You have no payments yet.")
        return
    payment = find_payment(ask_number("Payment number to confirm or cancel (0 to go back): "))
    if payment is None:
        return
    booking = find_booking(payment.booking_id)
    if booking.customer_email != customer.email or payment.status != "pending":
        print("That is not one of your pending payments.")
        return
    review_payment(payment)


def customer_menu(customer):
    while True:
        print("\n=== Customer menu ===")
        print("1. View destinations and fares")
        print("2. Make a booking")
        print("3. My bookings")
        print("4. Cancel a booking")
        print("5. Make a payment")
        print("6. My payments")
        print("7. Change password")
        print("0. Log out")
        choice = ask("Choose: ")
        if choice == "1":
            show_destinations()
        elif choice == "2":
            make_booking(customer)
        elif choice == "3":
            show_customer_bookings(customer)
        elif choice == "4":
            cancel_booking(customer)
        elif choice == "5":
            make_payment(customer)
        elif choice == "6":
            show_customer_payments(customer)
        elif choice == "7":
            if change_password(customer):
                return  # back to the start screen to log in again
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


# ---------- driver pages ----------

def show_booking_payment(booking):
    payment = find_payment_for_booking(booking.booking_id)
    if payment is None:
        print("   No payment has been made for this booking yet.")
    else:
        print("   ", end="")
        payment.show()


def show_driver_bookings(driver):
    # returns how many bookings are still waiting for the driver's answer
    print("\n--- My assigned bookings ---")
    found = False
    waiting = 0
    for booking in bookings:
        mine = booking.driver_email == driver.email
        if mine and (booking.status == "assigned" or booking.status == "accepted"):
            booking.show()
            customer = find_user(booking.customer_email)
            if customer is not None:  # so the driver can call the customer
                print("   Customer: " + customer.name + ", phone: " + customer.phone)
            found = True
            if booking.status == "assigned":
                waiting = waiting + 1
    if not found:
        print("No bookings are assigned to you right now.")
    return waiting


def view_assigned_bookings(driver):
    waiting = show_driver_bookings(driver)
    if waiting == 0:
        return
    if ask_yes("\nAccept or reject a booking now?"):
        answer_booking(driver)


def answer_booking(driver):
    booking = find_booking(ask_number("Booking number to accept or reject: "))
    if booking is None or booking.driver_email != driver.email or booking.status != "assigned":
        print("That booking is not waiting for your answer.")
        return
    print("1. Accept")
    print("2. Reject")
    choice = ask("Choose: ")
    if choice == "1":
        booking.status = "accepted"
        storage.save_all(storage.BOOKINGS_FILE, bookings)
        print("Booking accepted.")
        show_booking_payment(booking)
    elif choice == "2":
        booking.status = "pending"
        booking.driver_email = "none"
        storage.save_all(storage.BOOKINGS_FILE, bookings)
        print("Booking rejected. The admin can now give it to another driver.")
    else:
        print("Invalid choice.")


def complete_trip(driver):
    show_driver_bookings(driver)
    booking = find_booking(ask_number("Booking number to complete: "))
    if booking is None or booking.driver_email != driver.email or booking.status != "accepted":
        print("That is not one of your accepted bookings.")
        return
    booking.status = "completed"
    storage.save_all(storage.BOOKINGS_FILE, bookings)
    print("Trip completed.")
    show_booking_payment(booking)


def show_driver_payments(driver):
    print("\n--- Payments for my trips ---")
    found = False
    for booking in bookings:
        mine = booking.driver_email == driver.email
        if mine and (booking.status == "accepted" or booking.status == "completed"):
            booking.show()
            show_booking_payment(booking)
            found = True
    if not found:
        print("You have no accepted or completed trips yet.")


def driver_menu(driver):
    while True:
        print("\n=== Driver menu ===")
        print("1. View my assigned bookings (accept or reject)")
        print("2. Complete a trip")
        print("3. View payments")
        print("4. Change password")
        print("0. Log out")
        choice = ask("Choose: ")
        if choice == "1":
            view_assigned_bookings(driver)
        elif choice == "2":
            complete_trip(driver)
        elif choice == "3":
            show_driver_payments(driver)
        elif choice == "4":
            if change_password(driver):
                return  # back to the start screen to log in again
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


# ---------- admin pages ----------

def show_all_bookings():
    print("\n--- All bookings ---")
    if len(bookings) == 0:
        print("There are no bookings yet.")
    for booking in bookings:
        booking.show()


def show_drivers():
    print("\n--- Drivers ---")
    for user in users:
        if user.role == "driver":
            user.show()


def assign_driver():
    print("\n--- Bookings waiting for a driver ---")
    waiting = 0
    for booking in bookings:
        if booking.status == "pending":
            booking.show()
            waiting = waiting + 1
    if waiting == 0:
        print("No bookings are waiting for a driver.")
        return

    booking = find_booking(ask_number("Booking number to assign: "))
    if booking is None or booking.status != "pending":
        print("That is not a pending booking.")
        return
    while True:
        show_drivers()
        email = ask("Driver's email (press Enter to go back): ").lower()
        if email == "":
            return
        driver = find_user(email)
        if driver is None or driver.role != "driver":
            print("No driver with that email.")
        elif not driver_is_free(driver, booking):
            # busy: the loop repeats so the admin can choose another driver
            print(driver.name + " already has a trip within an hour of that time.")
        else:
            booking.driver_email = driver.email
            booking.status = "assigned"
            storage.save_all(storage.BOOKINGS_FILE, bookings)
            print("Driver assigned. " + driver.name + " can now accept or reject it.")
            return


def add_destination():
    print("\n--- Add a destination ---")
    name = ask("Destination name: ")
    fare = ask_number("Fare in TT$: ")
    if name == "" or fare < 1:
        print("Name or fare not valid.")
        return
    for destination in destinations:
        if destination.name.lower() == name.lower():
            print("That destination already exists.")
            return
    destinations.append(Destination(name, fare))
    storage.save_all(storage.DESTINATIONS_FILE, destinations)
    print("Destination added.")


def show_all_payments():
    print("\n--- All payments ---")
    if len(payments) == 0:
        print("There are no payments yet.")
    for payment in payments:
        payment.show()


def admin_menu(admin):
    while True:
        print("\n=== Admin menu ===")
        print("1. View all bookings")
        print("2. View pending bookings and assign a driver")
        print("3. View drivers")
        print("4. View destinations and fares")
        print("5. Add a destination")
        print("6. View all payments")
        print("7. Change password")
        print("0. Log out")
        choice = ask("Choose: ")
        if choice == "1":
            show_all_bookings()
        elif choice == "2":
            assign_driver()
        elif choice == "3":
            show_drivers()
        elif choice == "4":
            show_destinations()
        elif choice == "5":
            add_destination()
        elif choice == "6":
            show_all_payments()
        elif choice == "7":
            if change_password(admin):
                return  # back to the start screen to log in again
        elif choice == "0":
            return
        else:
            print("Invalid choice.")


# ---------- start of the app ----------

def run():
    create_starting_data()
    while True:
        print("\n=== Taxi Booking ===")
        print("1. Log in")
        print("2. Register")
        print("0. Exit")
        choice = ask("Choose: ")
        if choice == "1":
            user = login()
            if user is not None:
                # the user's role decides which menu they get
                if user.role == "customer":
                    customer_menu(user)
                elif user.role == "driver":
                    driver_menu(user)
                elif user.role == "admin":
                    admin_menu(user)
        elif choice == "2":
            register()
        elif choice == "0":
            print("Goodbye!")
            return
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    run()