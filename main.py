import sqlite3
from tabulate import tabulate
connect=sqlite3.connect("restaurant_menu.db")
connect.row_factory = sqlite3.Row
cursor=connect.cursor()
def create_tables():
    cursor.execute("""CREATE TABLE IF NOT EXISTS Users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('Admin','Waiter','Cashier','Chef','Customer')),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP)
    """)
    cursor.execute("""CREATE TABLE IF NOT EXISTS Customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT,
        email TEXT UNIQUE,
        loyalty_points INTEGER DEFAULT 0)
    """)
    cursor.execute("""CREATE TABLE IF NOT EXISTS Menu_Items (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        category TEXT CHECK(category IN ('Starter','Main Course','Dessert','Drinks')),
        price REAL NOT NULL,
        availability INTEGER DEFAULT 1 )
    """) #1 = Available, 0 = Not Available
    cursor.execute("""CREATE TABLE IF NOT EXISTS Orders (
        order_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER,
        order_date TEXT DEFAULT CURRENT_TIMESTAMP,
        status TEXT CHECK(status IN ('Pending','Preparing','Served','Cancelled')) DEFAULT 'Pending',
        total_amount REAL,
        FOREIGN KEY (customer_id) REFERENCES Customers(customer_id)
    )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS Order_Details (
        order_detail_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        item_id INTEGER,
        quantity INTEGER NOT NULL,
        subtotal REAL,
        FOREIGN KEY (order_id) REFERENCES Orders(order_id),
        FOREIGN KEY (item_id) REFERENCES Menu_Items(item_id)
    )""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS Payments (
        payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        payment_date TEXT DEFAULT CURRENT_TIMESTAMP,
        amount REAL NOT NULL,
        payment_mode TEXT CHECK(payment_mode IN ('Cash','Card','UPI','Wallet')),
        status TEXT CHECK(status IN ('Paid','Pending','Refunded')) DEFAULT 'Pending',
        FOREIGN KEY (order_id) REFERENCES Orders(order_id)
    )""")

    connect.commit()
# ---------------- CREATE DEFAULT ADMIN ----------------
    cursor.execute("SELECT * FROM Users WHERE role='Admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO Users (name,password,role) VALUES (?,?,?)", ("admin", "admin123", "Admin"))
        connect.commit()
#---------------------------CUSTOMER REGISTRATION------------------------
def register_customer():
    print("\n===== CUSTOMER REGISTRATION =====")
    name = input("Enter your name: ").strip()
    phone = input("Enter phone number: ").strip()
    password = input("Set your password: ").strip()

    # Add to Customers table
    cursor.execute("INSERT INTO Customers (name, phone) VALUES (?, ?)", (name, phone))
    connect.commit()

    # Also create a login account in Users table
    cursor.execute("INSERT INTO Users (name, password, role) VALUES (?, ?, 'Customer')", (name, password))
    connect.commit()

    print(f" Registration successful! Welcome, {name}. You can now log in.")
# ---------------- LOGIN ----------------
def login():
    print("\n===== LOGIN =====")
    name = input("Username: ")
    password = input("Password: ")
    cursor.execute("SELECT * FROM Users WHERE name=? AND password=?", (name, password))
    result = cursor.fetchone()
    if result:
        print(f"Login successful! Role: {result['role']}")
        return result['role']
    print("Invalid credentials")
    return None
# ---------------- ROLE PERMISSIONS ----------------
VIEWABLE = { 
    "Admin": ["Users","Customers","Menu_Items","Orders","Order_Details","Payments"],
    "Chef": ["Menu_Items"],
    "Customer": ["Menu_Items"],
    "Waiter": ["Orders","Order_Details","Customers","Menu_Items"],
    "Cashier": ["Orders","Payments","customer","Order_Details"]}
ADDABLE = {
    "Admin": VIEWABLE["Admin"],
    "Chef": VIEWABLE["Chef"],
    "Waiter": ["Customers","Orders","Order_Details"],
    "Cashier": ["Payments"]}
DELETEABLE = {"Admin": VIEWABLE["Admin"]}
# ---------------- UTILITY FUNCTIONS ----------------
#VIEW--------------------------------
def view_table(role):
    tables = VIEWABLE.get(role, [])
    print("Accessible Tables:", tables)
    table = input("Enter table to view: ").title()
    if table not in tables:
        print("Access denied")
        return
    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()
    if not rows:
        print(f"{table} is empty.")
        return
    print("\n" + tabulate([list(r) for r in rows], headers=rows[0].keys(), tablefmt="grid") + "\n")
#ADD------------------------------------------------
def add_record(role):
    tables = ADDABLE.get(role, [])
    print("You can add to:", tables)
    table = input("Enter table to add record: ").title()
    if table not in tables:
        print("Access denied")
        return
    try:
        if table=="Users":
             name=input("Name: ")
             pwd=input("Password: ")
             user_role=input("Role (Admin/Waiter/Cashier/Chef/Customer): ")
             cursor.execute("INSERT INTO Users(name,password,role) VALUES (?,?,?)",(name,pwd,user_role))
        elif table=="Customers":
             name=input("Name: "); phone=input("Phone: ")
             cursor.execute("INSERT INTO Customers(name,phone) VALUES (?,?)",(name,phone))
        elif table=="Menu_Items":
             name=input("Item Name: "); 
             category=input("Category (Starter/Main Course/Dessert/Drinks): ")
             price=float(input("Price: ")); availability=int(input("Availability 1=Yes,0=No: "))
             cursor.execute("INSERT INTO Menu_Items(name,category,price,availability) VALUES (?,?,?,?)",(name,category,price,availability))
        elif table == "Orders":
            customer_id = int(input("Enter customer ID: "))
            total_amount = float(input("Total amount: "))
            cursor.execute("INSERT INTO Orders (customer_id,total_amount) VALUES (?,?)",
                           (customer_id, total_amount))
        elif table == "Order_Details":
            order_id = int(input("Enter order ID: "))
            item_id = int(input("Enter menu item ID: "))
            quantity = int(input("Enter quantity: "))
            subtotal=float(input("enter subtotal: "))
            cursor.execute("INSERT INTO Order_Details (order_id,item_id, quantity,subtotal) VALUES (?,?,?,?)",
                           (order_id, item_id, quantity,subtotal))
        elif table == "Payments":
            order_id = int(input("Enter order ID: "))
            amount = float(input("Enter amount: "))
            payment_mode = input("Enter method (Cash/Card/UPI/Wallet): ")
            status=input("Enter status in(Paid/Pending/Refunded): ")
            cursor.execute("INSERT INTO Payments (order_id, amount,payment_mode,status) VALUES (?,?,?,?)",
                           (order_id, amount,payment_mode,status))

        else:
             print("Add for this table not implemented yet")
    
        connect.commit()
        print("Record added.")
    except Exception as e:
      print("Error while inserting:", e)
#___________________________________EDIT_______________________________________________
def edit_record(role):
    tables = ADDABLE.get(role, [])
    print("You can edit:", tables)
    table = input("Enter table to edit record: ")
    if table not in tables:
            print("Access denied")
            return
    try:
        record_id = input(f"Enter {table} ID to edit: ")

        if table == "Users":
            new_name = input("New name: ")
            new_pwd = input("New password: ")
            new_role = input("New role (Admin/Waiter/Cashier/Chef/Customer): ")
            cursor.execute("UPDATE Users SET name=?, password=?, role=? WHERE user_id=?",
                        (new_name, new_pwd, new_role, record_id))

        elif table == "Customers":
            new_name = input("New name: ")
            new_phone = input("New phone: ")
            new_points = int(input("New loyalty points: "))
            cursor.execute("UPDATE Customers SET name=?, phone=?,loyalty_points=? WHERE customer_id=?",
                        (new_name, new_phone, new_points, record_id))

        elif table == "Menu_Items":
            new_name = input("New item name: ")
            new_category = input("Category (Starter/Main Course/Dessert/Drinks): ")
            new_price = float(input("New price: "))
            new_avail = int(input("Availability (1=Yes, 0=No): "))
            cursor.execute("UPDATE Menu_Items SET name=?, category=?, price=?, availability=? WHERE item_id=?",
                        (new_name, new_category, new_price, new_avail, record_id))

        elif table == "Orders":
            new_status = input("New status (Pending/Preparing/Served/Cancelled): ")
            new_total = float(input("New total amount: "))
            cursor.execute("UPDATE Orders SET status=?, total_amount=? WHERE order_id=?",
                        (new_status, new_total, record_id))

        elif table == "Order_Details":
            new_item_id=int(input("enter Item ID: "))
            new_qty = int(input("New quantity: "))
            new_subtotal = float(input("New subtotal: "))
            cursor.execute("UPDATE Order_Details SET item_id=?,quantity=?, subtotal=? WHERE order_detail_id=?",
                        (new_item_id,new_qty, new_subtotal, record_id))

        elif table == "Payments":
            new_amount = float(input("New amount: "))
            new_mode = input("Payment mode (Cash/Card/UPI/Wallet): ")
            new_status = input("Status (Paid/Pending/Refunded): ")
            cursor.execute("UPDATE Payments SET amount=?, payment_mode=?, status=? WHERE payment_id=?",
                        (new_amount, new_mode, new_status, record_id))
        else:
            print("Editing not implemented.")
            return

        connect.commit()
        print("Record updated successfully!")
    except Exception as e:
      print("Error while inserting:", e)
#DELETE-------------------------------------------
def delete_record(role):
    tables = DELETEABLE.get(role, [])
    print("You can delete from:", tables)
    table = input("Enter table to delete record: ")

    if table not in tables:
        print("Access denied")
        return

    record_id = input(f"Enter {table} ID to delete: ")
    confirm = input("Are you sure? (yes/no): ")

    if confirm.lower() != "yes":
        print("Delete cancelled.")
        return
    try:
        if table == "Users":
            cursor.execute("DELETE FROM Users WHERE user_id=?", (record_id,))
        elif table == "Customers":
            cursor.execute("DELETE FROM Customers WHERE customer_id=?", (record_id,))
        elif table == "Menu_Items":
            cursor.execute("DELETE FROM Menu_Items WHERE item_id=?", (record_id,))
        elif table == "Orders":
            cursor.execute("DELETE FROM Orders WHERE order_id=?", (record_id,))
        elif table == "Order_Details":
            cursor.execute("DELETE FROM Order_Details WHERE order_detail_id=?", (record_id,))
        elif table == "Payments":
            cursor.execute("DELETE FROM Payments WHERE payment_id=?", (record_id,))
            return

        connect.commit()
        print("Record deleted successfully!")
    except Exception as e:
      print("Error while inserting:", e)
# ---------------- MAIN MENU ----------------
def main_menu(role):
    while True:
        print(f"\n=== {role.upper()} MENU ===")

        if role == "Admin":
            print("1. View tables")
            print("2. Add data to tables")
            print("3. Edit tables")
            print("4. Delete tables")
            print("5. Logout")

        elif role == "Chef":
            print("1. View tables")
            print("2. Add Menu_Items")
            print("3. Manage Menu ")
            print("4. Logout")

        elif role == "Cashier":
            print("1. View Payments,orders")
            print("2. Add Payment Records")
            print("3. Manage payments")
            print("4. logout")

        elif role == "Waiter":
            print("1. View Menu & Orders")
            print("2. Add Orders & Customers ")
            print("3. Manage Orders")
            print("4. Logout")

        elif role == "Customer":
            print("1. View Menu Items")
            print("2. Logout")

        choice = input("Enter choice: ")
        if choice == "1":
            view_table(role)
        elif choice == "2"and role in ["Admin", "Chef", "Cashier", "Waiter"]:
            add_record(role)
        elif choice == "3" and role in ["Admin", "Chef", "Cashier", "Waiter"]:
            edit_record(role)
        elif choice == "4" and role == "Admin":
            delete_record(role)
        elif choice in ["5","4","2"] and role in ["Customer", "Chef", "Cashier", "Waiter","Admin"]:
            print("Logging out...")
            break
        else:
            print(" Invalid choice.")
# ---------------- RUN ----------------
if __name__ == "__main__":
    create_tables()

    while True:
        print("\n===== WELCOME TO RESTAURANT SYSTEM =====")
        print("1. Login")
        print("2. Customer Registration")
        print("3. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            role = login()
            if role:
                main_menu(role)

        elif choice == "2":
            register_customer()

        elif choice == "3":
            print("Exiting... Goodbye!")
            break

        else:
            print("Invalid choice. Try again.")
    
    connect.close()


    
