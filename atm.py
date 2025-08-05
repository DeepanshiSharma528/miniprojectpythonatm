import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ADMIN_FILE = os.path.join(BASE_DIR, "admin", "admin.txt")
USERS_DIR = os.path.join(BASE_DIR, "users")
AUTO_FILE = os.path.join(BASE_DIR, "autonumber.txt")
os.makedirs(USERS_DIR, exist_ok=True)

def welcome():
    print("~~~~~~~~~~ Welcome to CITYBANK ~~~~~~~~~~")
    print("1. Admin")
    print("2. User")
    choice = input("Enter your choice: ")
    return choice

def admin_login():
    name = input("Enter admin name: ")
    password = input("Enter password: ")
    code = input("Enter secret code: ")

    with open(ADMIN_FILE, "r") as f:
        creds = dict(line.strip().split(":") for line in f)

    if creds["adminname"] == name and creds["password"] == password and creds["secretcode"] == code:
        print("Admin login successful.")
        admin_menu()
    else:
        print("Invalid admin credentials.")

def admin_menu():
    while True:
        print("\nADMIN MENU")
        print("1. Add New User")
        print("2. View Users List")
        print("3. Delete User")
        print("4. Update User Info")
        print("5. Exit")
        choice = input("Choose an option: ")

        if choice == "1":
            add_new_user()
        elif choice == "2":
            view_users_list()
        elif choice == "3":
            delete_user()
        elif choice == "4":
            update_user_info()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")

def add_new_user():
    if not os.path.exists(AUTO_FILE):
        with open(AUTO_FILE, "w") as af:
            af.write("100")

    with open(AUTO_FILE, "r") as af:
        last_number = int(af.read().strip())
    accNo = str(last_number + 1)

    with open(AUTO_FILE, "w") as af:
        af.write(accNo)

    firstname = input("Enter first name: ")
    lastname = input("Enter last name: ")
    availablebalance = input("Enter initial balance: ")

    username = f"{firstname}_{accNo}"
    password = f"{username}@{accNo}**"
    pin = input("Set PIN: ")

    details = {
        "accNo": accNo,
        "firstname": firstname,
        "lastname": lastname,
        "availablebalance": availablebalance,
        "username": username,
        "password": password,
        "pin": pin
    }

    update_user_file(accNo, details)
    print(f"\nNew user created.\nAccount Number: {accNo}\nUsername: {username}\nPassword: {password}")

def view_users_list():
    print("\nExisting Users:")
    for filename in os.listdir(USERS_DIR):
        if filename.endswith(".txt"):
            print(filename.replace(".txt", ""))

def delete_user():
    accNo = input("Enter account number to delete: ")
    user_file = os.path.join(USERS_DIR, f"{accNo}.txt")
    if os.path.exists(user_file):
        os.remove(user_file)
        print(f"User {accNo} deleted.")
    else:
        print("Account not found.")

def update_user_info():
    accNo = input("Enter account number to update: ")
    user_file = os.path.join(USERS_DIR, f"{accNo}.txt")
    if not os.path.exists(user_file):
        print("Account not found.")
        return

    details = {}
    with open(user_file, "r") as f:
        for line in f:
            if ":" in line:
                key, value = line.strip().split(":", 1)
                details[key.strip()] = value.strip()

    print("\nCurrent details:")
    for key, value in details.items():
        print(f"{key}: {value}")

    field = input("Enter field to update (firstname/lastname/username/password/pin/availablebalance): ")
    if field in details:
        new_value = input(f"Enter new value for {field}: ")
        details[field] = new_value
        update_user_file(accNo, details)
        print("User info updated.")
    else:
        print("Invalid field.")

def user_login():
    accNo = input("Enter account number: ").strip()
    username = input("Enter username: ").strip()
    password = input("Enter password: ").strip()

    user_file = os.path.join(USERS_DIR, f"{accNo}.txt")
    if not os.path.exists(user_file):
        print("Account not found.")
        return

    details = {}
    with open(user_file, "r") as f:
        for line in f:
            if ":" in line:
                parts = line.strip().split(":", 1)
                if len(parts) == 2:
                    key, value = parts
                    details[key.strip()] = value.strip()

    if details.get("username") == username and details.get("password") == password:
        print("Login successful.")
        user_menu(accNo, details)
    else:
        print("Invalid credentials.")

def user_menu(accNo, details):
    while True:
        print("\nUSER MENU")
        print("1. View Account Details")
        print("2. Withdraw")
        print("3. Deposit")
        print("4. Transfer")
        print("5. Change PIN")
        print("6. Exit")
        choice = input("Choose an option: ")

        if choice in ["2", "3", "4", "5"]:
            pin = input("Enter PIN: ")
            if pin != details["pin"]:
                print("Incorrect PIN.")
                continue

        if choice == "1":
            for key, value in details.items():
                print(f"{key}: {value}")
            update_user_file(accNo, details)

        elif choice == "2":
            withdraw(accNo, details)
        elif choice == "3":
            deposit(accNo, details)
        elif choice == "4":
            transfer(accNo, details)
        elif choice == "5":
            change_pin(accNo, details)
        elif choice == "6":
            break
        else:
            print("Invalid choice.")

def withdraw(accNo, details):
    amount = float(input("Enter amount to withdraw: "))
    balance = float(details["availablebalance"])
    if amount > balance:
        print("Insufficient funds.")
    else:
        details["availablebalance"] = str(balance - amount)
        update_user_file(accNo, details)
        print("Withdrawal successful.")

def deposit(accNo, details):
    amount = float(input("Enter amount to deposit: "))
    balance = float(details["availablebalance"])
    details["availablebalance"] = str(balance + amount)
    update_user_file(accNo, details)
    print("Deposit successful.")

def transfer(accNo, details):
    target_acc = input("Enter target account number: ")
    target_file = os.path.join(USERS_DIR, f"{target_acc}.txt")
    if not os.path.exists(target_file):
        print("Target account not found.")
        return

    amount = float(input("Enter amount to transfer: "))
    balance = float(details["availablebalance"])
    if amount > balance:
        print("Insufficient funds.")
        return

    target_details = {}
    with open(target_file, "r") as f:
        for line in f:
            if ":" in line:
                key, value = line.strip().split(":", 1)
                target_details[key] = value

    details["availablebalance"] = str(balance - amount)
    target_details["availablebalance"] = str(float(target_details["availablebalance"]) + amount)

    update_user_file(accNo, details)
    update_user_file(target_acc, target_details)
    print("Transfer successful.")

def change_pin(accNo, details):
    new_pin = input("Enter new PIN: ")
    details["pin"] = new_pin
    update_user_file(accNo, details)
    print("PIN changed successfully.")

def update_user_file(accNo, details):
    user_file = os.path.join(USERS_DIR, f"{accNo}.txt")
    with open(user_file, "w") as f:
        for key, value in details.items():
            f.write(f"{key}:{value}\n")

if __name__ == "__main__":
    choice = welcome()
    if choice == "1":
        admin_login()
    elif choice == "2":
        user_login()
    else:
        print("Invalid choice.")
