
class User:

    def __init__(self, email, password, name, address, phone):
        self.email = email  
        self.password = password
        self.name = name
        self.address = address
        self.phone = phone
        self.role = "user"

    def check_password(self, password):
        return self.password == password

    def to_line(self):
        return (self.role + "|" + self.email + "|" + self.password + "|"
                + self.name + "|" + self.address + "|" + self.phone)

    def to_row(self):
        return (self.email, self.role, self.password, self.name, self.address, self.phone)

    def show(self):
        print(self.name.capitalize() + " (" + self.email + ")")
        print("   Address: " + self.address + ", phone: " + self.phone)


class Customer(User):
    def __init__(self, email, password, name, address, phone):
        super().__init__(email, password, name, address, phone)
        self.role = "customer"


class Driver(User):
    def __init__(self, email, password, name, address, phone):
        super().__init__(email, password, name, address, phone)
        self.role = "driver"


class Admin(User):
    def __init__(self, email, password, name, address, phone):
        super().__init__(email, password, name, address, phone)
        self.role = "admin"


class Destination:
    def __init__(self, name, fare):
        self.name = name
        self.fare = fare  

    def to_line(self):
        return self.name + "|" + str(self.fare)

    def to_row(self):
        return (self.name, self.fare)

    def show(self):
        print(self.name.capitalize() + " - TT$" + str(self.fare))


class Booking:
    def __init__(self, booking_id, customer_email, driver_email, pickup,
                 destination, fare, date, time, status):
        self.booking_id = booking_id
        self.customer_email = customer_email
        self.driver_email = driver_email  
        self.pickup = pickup
        self.destination = destination
        self.fare = fare
        self.date = date  
        self.time = time  
        
        self.status = status

    def to_line(self):
        return (str(self.booking_id) + "|" + self.customer_email + "|"
                + self.driver_email + "|" + self.pickup + "|" + self.destination
                + "|" + str(self.fare) + "|" + self.date + "|" + self.time
                + "|" + self.status)

    def to_row(self):
        return (self.booking_id, self.customer_email, self.driver_email, self.pickup, 
                self.destination, self.fare, self.date, self.time, self.status)

    def show(self):
        print("Booking #" + str(self.booking_id) + ": " + self.date + " " + self.time
              + ", " + self.pickup + " -> " + self.destination
              + ", TT$" + str(self.fare))
        print("   Status: " + self.status + ", customer: " + self.customer_email
              + ", driver: " + self.driver_email)


class Payment:
    def __init__(self, payment_id, booking_id, amount, method, status):
        self.payment_id = payment_id
        self.booking_id = booking_id
        self.amount = amount
        self.method = method  
        self.status = status  

    def to_line(self):
        return (str(self.payment_id) + "|" + str(self.booking_id) + "|"
                + str(self.amount) + "|" + self.method + "|" + self.status)

    def to_row(self):
        return (self.payment_id, self.booking_id, self.amount, self.method, self.status)

    def show(self):
        print("Payment #" + str(self.payment_id) + " for booking #"
              + str(self.booking_id) + ": TT$" + str(self.amount)
              + " by " + self.method + " - " + self.status)