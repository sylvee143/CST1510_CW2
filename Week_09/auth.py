"""auth.py - Week 9: register and log in from the terminal.

Passwords are hashed with bcrypt. Users are kept in DATA/users.txt, one per line: username,hash
"""
from pathlib import Path
import bcrypt

USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"

def generate_hash(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def is_valid_hash(password, stored_hash):
    return bcrypt.checkpw(password.encode(), stored_hash.encode())

# alias so both names work
check_password = is_valid_hash

def user_exists(username, users_file=USERS_FILE):
    if not users_file.exists():
        return False
    with open(users_file, "r") as file:
        for line in file:
            name, _ = line.strip().split(",", 1)
            if name.lower() == username.lower():
                return True
    return False

def valid_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    return True, "OK"

def register_user(username, password, users_file=USERS_FILE):
    if user_exists(username, users_file):
        return False, "Username already exists."
    ok, message = valid_password(password)
    if not ok:
        return False, message
    users_file.parent.mkdir(parents=True, exist_ok=True)
    with open(users_file, "a") as file:
        file.write(f"{username},{generate_hash(password)}\n")
    return True, "Registered. You can now log in."

def login_user(username, password, users_file=USERS_FILE):
    if not users_file.exists():
        return False, "Invalid username or password."
    with open(users_file, "r") as file:
        for line in file:
            name, stored_hash = line.strip().split(",", 1)
            if name.lower() == username.lower():
                if is_valid_hash(password, stored_hash):
                    return True, f"Welcome back, {name}!"
                else:
                    return False, "Invalid username or password."
    return False, "Invalid username or password."

def main():
    while True:
        print("\n1. Register\n2. Log in\n3. Exit")
        choice = input("> ")
        if choice == "3":
            print("Goodbye!")
            break
        if choice in ("1", "2"):
            name = input("Username: ")
            password = input("Password: ")
            if choice == "1":
                ok, message = register_user(name, password)
            else:
                ok, message = login_user(name, password)
            print(("OK: " if ok else "NO: ") + message)

if __name__ == "__main__":
    main()