from db import get_connection
import tkinter as tk
from tkinter import messagebox

def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)
    

    cur.execute("""
    CREATE TABLE IF NOT EXISTS tickets (
        ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        priority TEXT,
        status TEXT,
        created_by INTEGER
    )
    """)

    # Insert admin if not exists
    cur.execute("""
    INSERT OR IGNORE INTO users (username, password, role)
    VALUES ('admin', 'admin123', 'admin')
    """)

    conn.commit()
    conn.close()

create_tables()

root = tk.Tk()
root.title("IT Helpdesk System")
root.geometry("400x300")

tk.Label(root, text="IT Helpdesk Login", font=("Arial", 16)).pack(pady=10)

tk.Label(root, text="Username").pack()
username_entry = tk.Entry(root)
username_entry.pack()

tk.Label(root, text="Password").pack()
password_entry = tk.Entry(root, show="*")
password_entry.pack()

def restart_app():
    import os, sys
    os.execl(sys.executable, sys.executable, *sys.argv)


def register_user():
    win = tk.Tk()
    win.title("User Registration")
    win.geometry("300x250")

    tk.Label(win, text="Register User", font=("Arial", 14)).pack(pady=10)

    tk.Label(win, text="Username").pack()
    uname = tk.Entry(win)
    uname.pack()

    tk.Label(win, text="Password").pack()
    pwd = tk.Entry(win, show="*")
    pwd.pack()

    def save_user():
        if not uname.get() or not pwd.get():
            messagebox.showerror("Error", "All fields required")
            return

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (username, password, role) VALUES (?, ?, 'user')",
                (uname.get(), pwd.get())
            )
            conn.commit()
            messagebox.showinfo("Success", "User registered successfully")
            win.destroy()
        except:
            messagebox.showerror("Error", "Username already exists")
        finally:
            conn.close()

    tk.Button(win, text="Register", command=save_user).pack(pady=15)


def login():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT user_id, role FROM users WHERE username=? AND password=?",
        (username_entry.get(), password_entry.get())
    )
    result = cur.fetchone()
    conn.close()

    if result:
        user_id, role = result
        root.destroy()
        if role == "admin":
            admin_dashboard()
        else:
            user_dashboard(user_id)
    else:
        messagebox.showerror("Error", "Invalid credentials")
tk.Button(root, text="Login", command=login).pack(pady=20)
tk.Button(root, text="Register New User", command=register_user).pack()

def user_dashboard(user_id):
    win = tk.Tk()
    win.title("User Dashboard")
    win.geometry("400x350")

    tk.Label(win, text="Raise IT Ticket", font=("Arial", 14)).pack(pady=10)

    tk.Label(win, text="Title").pack()
    title_entry = tk.Entry(win)
    title_entry.pack()

    tk.Label(win, text="Description").pack()
    desc_entry = tk.Entry(win)
    desc_entry.pack()

    tk.Label(win, text="Priority").pack()
    priority_var = tk.StringVar(value="Low")
    tk.OptionMenu(win, priority_var, "Low", "Medium", "High").pack()

    def submit_ticket():
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO tickets (title, description, priority, status, created_by)
        VALUES (?, ?, ?, 'Open', ?)
        """, (title_entry.get(), desc_entry.get(), priority_var.get(), user_id))

        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Ticket Raised Successfully")
        title_entry.delete(0, tk.END)
        desc_entry.delete(0, tk.END)

    tk.Button(win, text="Submit Ticket", command=submit_ticket).pack(pady=20)
    def logout():
        win.destroy()
        restart_app()

    tk.Button(win, text="Logout", command=logout).pack(pady=10)

    win.mainloop()

def admin_dashboard():
    win = tk.Tk()
    win.title("Admin Dashboard")
    win.geometry("600x400")

    tk.Label(win, text="All IT Tickets", font=("Arial", 14)).pack(pady=10)

    listbox = tk.Listbox(win, width=80)
    listbox.pack(pady=10)

    def load_tickets():
        listbox.delete(0, tk.END)
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
        SELECT ticket_id, title, priority, status
        FROM tickets
        """)
        tickets = cur.fetchall()
        conn.close()

        for t in tickets:
            listbox.insert(
                tk.END,
                f"ID:{t[0]} | {t[1]} | Priority:{t[2]} | Status:{t[3]}"
            )

    load_tickets()

    tk.Label(win, text="Update Status").pack()
    status_var = tk.StringVar(value="In Progress")
    tk.OptionMenu(win, status_var, "Open", "In Progress", "Closed").pack()

    def update_status():
        selection = listbox.curselection()
        if not selection:
            messagebox.showerror("Error", "Select a ticket first")
            return

        ticket_text = listbox.get(selection[0])
        ticket_id = ticket_text.split("|")[0].split(":")[1]

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE tickets SET status=? WHERE ticket_id=?",
            (status_var.get(), ticket_id)
        )
        conn.commit()
        conn.close()

        messagebox.showinfo("Success", "Ticket status updated")
        load_tickets()

    tk.Button(win, text="Update Status", command=update_status).pack(pady=10)
    def logout():
        win.destroy()
        restart_app()

    tk.Button(win, text="Logout", command=logout).pack(pady=10)

    win.mainloop()




root.mainloop()
