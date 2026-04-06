import sqlite3
import hashlib
import csv
import os
from datetime import datetime
from getpass import getpass
import time

# ===============================
# CONFIGURATION & THEMES
# ===============================
DB_FILE = "jabha_store.db"
PROGRESS_BAR_MAX = 50
ROLES = ["admin", "manager", "user"]

THEMES = {
    "dark": {"logo": "\033[95m", "header": "\033[96m", "ok": "\033[92m", "warn": "\033[93m",
             "fail": "\033[91m", "progress": "\033[94m", "table_border": "\033[90m", "end": "\033[0m"},
    "light": {"logo": "\033[95m", "header": "\033[94m", "ok": "\033[92m", "warn": "\033[93m",
              "fail": "\033[91m", "progress": "\033[96m", "table_border": "\033[90m", "end": "\033[0m"},
    "retro": {"logo": "\033[94m", "header": "\033[95m", "ok": "\033[92m", "warn": "\033[93m",
              "fail": "\033[91m", "progress": "\033[92m", "table_border": "\033[90m", "end": "\033[0m"}
}

CURRENT_THEME = THEMES["dark"]

# ===============================
# UTILITY FUNCTIONS
# ===============================
def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def pause():
    input("\nPress Enter to continue...")


# ===============================
# DATABASE SETUP
# ===============================
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        role TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT,
        product TEXT,
        quantity INTEGER,
        price REAL,
        date TEXT
    )''')
    conn.commit()
    conn.close()


# ===============================
# HEADER / LOGO
# ===============================
def show_header():
    print(f"""{CURRENT_THEME['logo']}
      ____.       .__            _______ __           
     |    | _____ |__| ____     \      \  |__  __ __ 
     |    |/     \|  |/ __ \    /   |   \  |  \  |  \\
 /\__|    |  Y Y  \  \  ___/   /    |    \  |  /  |  /
 \________|__|_|  /__|\___  >  \____|__  /____/|____/ 
               \/         \/           \/            
{CURRENT_THEME['end']}
{CURRENT_THEME['ok']}Welcome to JABHA STORE - Professional Retail Management Tool!{CURRENT_THEME['end']}
{CURRENT_THEME['ok']}Manage orders, track revenue, cancel orders, and grow your business efficiently.{CURRENT_THEME['end']}
""")


def clear_below_header():
    clear_screen()
    show_header()


# ===============================
# LOGIN & USER FUNCTIONS
# ===============================
def create_user(username, password, role="user"):
    if role not in ROLES:
        print(f"{CURRENT_THEME['fail']}Invalid role!{CURRENT_THEME['end']}")
        return
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                  (username, hash_password(password), role))
        conn.commit()
        print(f"{CURRENT_THEME['ok']}User '{username}' created with role '{role}'.{CURRENT_THEME['end']}")
    except sqlite3.IntegrityError:
        print(f"{CURRENT_THEME['fail']}Username already exists!{CURRENT_THEME['end']}")
    conn.close()


def login():
    username = input(f"{CURRENT_THEME['header']}Username: {CURRENT_THEME['end']}")
    password = getpass(f"{CURRENT_THEME['header']}Password: {CURRENT_THEME['end']}")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT password_hash, role FROM users WHERE username=?", (username,))
    row = c.fetchone()
    conn.close()
    if row and row[0] == hash_password(password):
        print(f"{CURRENT_THEME['ok']}Login successful! Role: {row[1]}{CURRENT_THEME['end']}")
        time.sleep(1)
        clear_below_header()
        return username, row[1]
    else:
        print(f"{CURRENT_THEME['fail']}Invalid credentials!{CURRENT_THEME['end']}")
        return None, None


# ===============================
# ORDER MANAGEMENT
# ===============================
def add_order():
    clear_below_header()
    print(f"{CURRENT_THEME['header']}--- Add New Order ---{CURRENT_THEME['end']}")
    customer = input("Customer Name: ")
    product = input("Product: ")
    quantity = int(input("Quantity: "))
    price = float(input("Price per unit: "))
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO orders (customer_name, product, quantity, price, date) VALUES (?, ?, ?, ?, ?)",
              (customer, product, quantity, price, date))
    conn.commit()
    conn.close()
    print(f"{CURRENT_THEME['ok']}Order added successfully!{CURRENT_THEME['end']}")
    pause()
    clear_below_header()


def cancel_order():
    clear_below_header()
    print(f"{CURRENT_THEME['warn']}--- Cancel Order ---{CURRENT_THEME['end']}")
    list_orders()
    try:
        order_id = int(input("Enter Order ID to cancel: "))
    except ValueError:
        print(f"{CURRENT_THEME['fail']}Invalid ID!{CURRENT_THEME['end']}")
        pause()
        return
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM orders WHERE id=?", (order_id,))
    if not c.fetchone():
        print(f"{CURRENT_THEME['fail']}Order not found!{CURRENT_THEME['end']}")
    else:
        c.execute("DELETE FROM orders WHERE id=?", (order_id,))
        conn.commit()
        print(f"{CURRENT_THEME['ok']}Order {order_id} canceled successfully!{CURRENT_THEME['end']}")
    conn.close()
    pause()
    clear_below_header()


def list_orders():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, customer_name, product, quantity, price, date FROM orders ORDER BY date DESC")
    rows = c.fetchall()
    conn.close()
    if not rows:
        print(f"{CURRENT_THEME['warn']}No orders found.{CURRENT_THEME['end']}")
        return
    headers = ["ID", "Customer", "Product", "Qty", "Price", "Date"]
    col_widths = [max(len(str(r[i])) for r in rows + [headers]) + 2 for i in range(len(headers))]
    # Top border
    print(CURRENT_THEME['table_border'] + "┌" + "┬".join("─" * w for w in col_widths) + "┐" + CURRENT_THEME['end'])
    # Header row
    print(CURRENT_THEME['table_border'] + "│" + CURRENT_THEME['end'] + "".join(
        f"{CURRENT_THEME['header']}{headers[i]:<{col_widths[i]}}{CURRENT_THEME['end']}" for i in
        range(len(headers))) + CURRENT_THEME['table_border'] + "│" + CURRENT_THEME['end'])
    print(CURRENT_THEME['table_border'] + "├" + "┼".join("─" * w for w in col_widths) + "┤" + CURRENT_THEME['end'])
    # Data rows
    for r in rows:
        print(CURRENT_THEME['table_border'] + "│" + CURRENT_THEME['end'] + "".join(
            f"{str(r[i]):<{col_widths[i]}}" for i in range(len(headers))) + CURRENT_THEME['table_border'] + "│" + CURRENT_THEME['end'])
    print(CURRENT_THEME['table_border'] + "└" + "┴".join("─" * w for w in col_widths) + "┘" + CURRENT_THEME['end'])


# ===============================
# DASHBOARD & CSV
# ===============================
def export_csv():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM orders")
    rows = c.fetchall()
    conn.close()
    filename = f"orders_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Customer", "Product", "Quantity", "Price", "Date"])
        writer.writerows(rows)
    print(f"{CURRENT_THEME['ok']}Orders exported to {filename}{CURRENT_THEME['end']}")
    pause()
    clear_below_header()


def dashboard():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT SUM(quantity*price) FROM orders")
    total = c.fetchone()[0] or 0
    c.execute("SELECT product, SUM(quantity*price) FROM orders GROUP BY product")
    products = c.fetchall()
    c.execute("SELECT strftime('%Y-%m', date), SUM(quantity*price) FROM orders GROUP BY strftime('%Y-%m', date)")
    months = c.fetchall()
    conn.close()
    clear_below_header()
    print(f"{CURRENT_THEME['header']}=== DASHBOARD ==={CURRENT_THEME['end']}")
    print(f"Total Revenue: {CURRENT_THEME['ok']}${total:.2f}{CURRENT_THEME['end']}\n")
    if products:
        max_total = max(t for _, t in products)
        print(f"{CURRENT_THEME['header']}Revenue by Product:{CURRENT_THEME['end']}")
        for p, t in products:
            bar_len = int((t / max_total) * PROGRESS_BAR_MAX) if max_total else 0
            bar = CURRENT_THEME['progress'] + "█" * bar_len + CURRENT_THEME['end']
            print(f"{p:<15} ${t:>10.2f} | {bar}")
    print()
    if months:
        max_total = max(t for _, t in months)
        print(f"{CURRENT_THEME['header']}Monthly Revenue:{CURRENT_THEME['end']}")
        for m, t in months:
            bar_len = int((t / max_total) * PROGRESS_BAR_MAX) if max_total else 0
            bar = CURRENT_THEME['progress'] + "█" * bar_len + CURRENT_THEME['end']
            print(f"{m:<10} ${t:>10.2f} | {bar}")
    pause()
    clear_below_header()


# ===============================
# PASSWORD / BACKUP / USER MANAGEMENT
# ===============================
def change_password(username):
    old = getpass("Old password: ")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT password_hash FROM users WHERE username=?", (username,))
    row = c.fetchone()
    if row and row[0] == hash_password(old):
        new = getpass("New password: ")
        c.execute("UPDATE users SET password_hash=? WHERE username=?", (hash_password(new), username))
        conn.commit()
        print(f"{CURRENT_THEME['ok']}Password changed successfully!{CURRENT_THEME['end']}")
    else:
        print(f"{CURRENT_THEME['fail']}Old password incorrect!{CURRENT_THEME['end']}")
    conn.close()
    pause()
    clear_below_header()


def backup_db():
    backup_file = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    with open(DB_FILE, "rb") as orig, open(backup_file, "wb") as backup:
        backup.write(orig.read())
    print(f"{CURRENT_THEME['ok']}Database backed up to {backup_file}{CURRENT_THEME['end']}")
    pause()
    clear_below_header()


def manage_users():
    while True:
        print(f"""
{CURRENT_THEME['header']}=== User Management ==={CURRENT_THEME['end']}
1. Create User
2. List Users
3. Delete User
4. Back
""")
        choice = input("Choice: ")
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        if choice == "1":
            uname = input("Username: ")
            pw = getpass("Password: ")
            role = input(f"Role ({', '.join(ROLES)}): ")
            create_user(uname, pw, role)
        elif choice == "2":
            c.execute("SELECT id, username, role FROM users")
            rows = c.fetchall()
            print(f"{CURRENT_THEME['header']}ID | Username | Role{CURRENT_THEME['end']}")
            for r in rows:
                print(f"{r[0]} | {r[1]} | {r[2]}")
            pause()
        elif choice == "3":
            uname = input("Username to delete: ")
            if uname == "admin":
                print(f"{CURRENT_THEME['fail']}Cannot delete initial admin!{CURRENT_THEME['end']}")
                pause()
                continue
            c.execute("DELETE FROM users WHERE username=?", (uname,))
            conn.commit()
            print(f"{CURRENT_THEME['ok']}User '{uname}' deleted.{CURRENT_THEME['end']}")
            pause()
        elif choice == "4":
            conn.close()
            break
        conn.close()
        clear_below_header()


def select_theme():
    global CURRENT_THEME
    print("Available themes:", ", ".join(THEMES.keys()))
    choice = input("Choose theme: ")
    if choice in THEMES:
        CURRENT_THEME = THEMES[choice]
        print(f"{CURRENT_THEME['ok']}Theme changed to {choice}{CURRENT_THEME['end']}")
    else:
        print(f"{CURRENT_THEME['warn']}Invalid theme!{CURRENT_THEME['end']}")
    pause()
    clear_below_header()


# ===============================
# MAIN MENU
# ===============================
def main_menu(username, role):
    while True:
        clear_below_header()
        print(f"""
{CURRENT_THEME['header']}=== MAIN MENU ==={CURRENT_THEME['end']}
1. Add Order
2. Cancel Order
3. List Orders
4. Export CSV
5. Dashboard
6. Backup Database
7. Change Password
8. Manage Users
9. Change Theme
10. Exit
""")
        choice = input("Choice: ")
        if choice == "1":
            if role in ["admin", "manager"]: add_order()
            else: print(f"{CURRENT_THEME['fail']}Permission denied!{CURRENT_THEME['end']}")
        elif choice == "2":
            if role in ["admin", "manager"]: cancel_order()
            else: print(f"{CURRENT_THEME['fail']}Permission denied!{CURRENT_THEME['end']}")
        elif choice == "3":
            list_orders()
            pause()
        elif choice == "4": export_csv()
        elif choice == "5": dashboard()
        elif choice == "6":
            if role == "admin": backup_db()
            else: print(f"{CURRENT_THEME['fail']}Permission denied!{CURRENT_THEME['end']}")
        elif choice == "7": change_password(username)
        elif choice == "8":
            if role == "admin": manage_users()
            else: print(f"{CURRENT_THEME['fail']}Permission denied!{CURRENT_THEME['end']}")
        elif choice == "9": select_theme()
        elif choice == "10": break
        else: print(f"{CURRENT_THEME['warn']}Invalid choice!{CURRENT_THEME['end']}")


# ===============================
# RUN PROGRAM
# ===============================
if __name__ == "__main__":
    clear_screen()
    show_header()
    init_db()
    # Create admin if none exists
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        print(f"{CURRENT_THEME['warn']}No users found. Create an admin account.{CURRENT_THEME['end']}")
        create_user(input("Admin username: "), getpass("Admin password: "), "admin")
    conn.close()
    user, role = login()
    if user:
        main_menu(user, role)
