import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import mysql.connector
import re

class MovieTicketSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Ticket Reservation System")
        self.root.state('zoomed')
        self.admin_username = "Nawshad"
        self.admin_password = "Nawshad123"
        self.is_admin_logged_in = False
        self.setup_gui()
        self.create_database()

    def setup_gui(self):
        # Main title
        title = tk.Label(self.root, text="Movie Ticket Reservation System", 
                        bd=4, relief="raised", fg="white", bg="navy",
                        font=("Arial", 40, "bold"))
        title.pack(side="top", fill="x")

        # Main frame
        main_frame = tk.Frame(self.root, bg=self.color(240, 240, 240))
        main_frame.pack(pady=20, padx=20, fill="both", expand=True)

        # Controls Frame
        controls_frame = tk.Frame(main_frame, bg=self.color(200, 200, 200))
        controls_frame.pack(fill="x", padx=10, pady=10)

        # Show selection
        tk.Label(controls_frame, text="Show Number:", bg=self.color(200, 200, 200),
                font=("Arial", 12)).grid(row=0, column=0, padx=5)
        self.show_var = tk.StringVar()
        self.show_cb = ttk.Combobox(controls_frame, textvariable=self.show_var,
                                     font=("Arial", 12), width=10)
        self.show_cb.grid(row=0, column=1, padx=5)
        self.show_cb.bind("<<ComboboxSelected>>", self.update_show_details)

        # Customer name
        tk.Label(controls_frame, text="Customer Name:", bg=self.color(200, 200, 200),
                font=("Arial", 12)).grid(row=0, column=2, padx=5)
        self.customer_name = tk.Entry(controls_frame, font=("Arial", 12), width=25)
        self.customer_name.grid(row=0, column=3, padx=5)

        # Buttons
        ttk.Button(controls_frame, text="Reserve", command=self.make_reservation).grid(row=0, column=4, padx=5)
        self.add_show_btn = ttk.Button(controls_frame, text="Add Show", command=self.add_show_window, state=tk.DISABLED)
        self.add_show_btn.grid(row=0, column=5, padx=5)
        self.delete_show_btn = ttk.Button(controls_frame, text="Delete Show", command=self.delete_show, state=tk.DISABLED)
        self.delete_show_btn.grid(row=0, column=6, padx=5)
        ttk.Button(controls_frame, text="View Reservations", command=self.view_reservations).grid(row=0, column=7, padx=5)
        self.auth_btn = ttk.Button(controls_frame, text="Admin Login", command=self.admin_login)
        self.auth_btn.grid(row=0, column=8, padx=5)

        # Shows Table
        columns = ("show_no", "show_time", "movie_name", "price", "seats")
        self.shows_table = ttk.Treeview(main_frame, columns=columns, show="headings")
        
        for col in columns:
            self.shows_table.heading(col, text=col.replace('_', ' ').title())
            self.shows_table.column(col, width=150, anchor="center")
            
        scroll_y = ttk.Scrollbar(main_frame, orient="vertical", command=self.shows_table.yview)
        self.shows_table.configure(yscroll=scroll_y.set)
        
        self.shows_table.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

        self.load_shows()

    def admin_login(self):
        if not self.is_admin_logged_in:
            login_window = tk.Toplevel(self.root)
            login_window.title("Admin Login")
            
            tk.Label(login_window, text="Username:").grid(row=0, column=0, padx=5, pady=5)
            username_entry = tk.Entry(login_window)
            username_entry.grid(row=0, column=1, padx=5, pady=5)
            
            tk.Label(login_window, text="Password:").grid(row=1, column=0, padx=5, pady=5)
            password_entry = tk.Entry(login_window, show="*")
            password_entry.grid(row=1, column=1, padx=5, pady=5)
            
            def verify_credentials():
                if (username_entry.get() == self.admin_username and 
                    password_entry.get() == self.admin_password):
                    self.is_admin_logged_in = True
                    self.add_show_btn.config(state=tk.NORMAL)
                    self.delete_show_btn.config(state=tk.NORMAL)
                    self.auth_btn.config(text="Admin Logout")
                    login_window.destroy()
                    messagebox.showinfo("Success", "Admin login successful!")
                else:
                    messagebox.showerror("Error", "Invalid credentials!")
            
            ttk.Button(login_window, text="Login", command=verify_credentials).grid(row=2, columnspan=2, pady=10)
        else:
            self.is_admin_logged_in = False
            self.add_show_btn.config(state=tk.DISABLED)
            self.delete_show_btn.config(state=tk.DISABLED)
            self.auth_btn.config(text="Admin Login")
            messagebox.showinfo("Info", "Admin logged out successfully")

    def create_database(self):
        conn = None
        cursor = None
        try:
            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password=""
            )
            cursor = conn.cursor()
            cursor.execute("CREATE DATABASE IF NOT EXISTS movie_db")
            cursor.execute("USE movie_db")
            cursor.execute("""CREATE TABLE IF NOT EXISTS shows (
                            show_no INT PRIMARY KEY,
                            show_time VARCHAR(50),
                            movie_name VARCHAR(100),
                            price DECIMAL(10,2),
                            seats INT)""")
            cursor.execute("""CREATE TABLE IF NOT EXISTS reservations (
                            reservation_id INT AUTO_INCREMENT PRIMARY KEY,
                            customer_name VARCHAR(100),
                            show_no INT,
                            reservation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            FOREIGN KEY (show_no) REFERENCES shows(show_no))""")
            
            cursor.execute("""
                INSERT IGNORE INTO shows (show_no, show_time, movie_name, price, seats)
                VALUES
                    (1, '18:00', 'Superman', 12.50, 100),
                    (2, '21:00', 'Deadpool & Wolverine', 15.00, 150),
                    (3, '15:30', 'The Batman', 14.00, 80)
            """)
            
            conn.commit()
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def load_shows(self):
        conn = None
        try:
            conn = self.db_connect()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM shows")
            shows = cursor.fetchall()
            
            self.shows_table.delete(*self.shows_table.get_children())
            show_numbers = []
            
            for show in shows:
                self.shows_table.insert('', 'end', values=show)
                show_numbers.append(str(show[0]))
            
            self.show_cb['values'] = show_numbers
                
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def db_connect(self):
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="movie_db"
        )

    def update_show_details(self, event=None):
        selected_show = self.show_var.get()
        if not selected_show:
            return
            
        conn = None
        try:
            conn = self.db_connect()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM shows WHERE show_no = %s", (selected_show,))
            show_details = cursor.fetchone()
            
            if show_details:
                messagebox.showinfo("Show Details",
                    f"Time: {show_details[1]}\nMovie: {show_details[2]}\n"
                    f"Price: ${show_details[3]}\nSeats Available: {show_details[4]}")
                    
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def make_reservation(self):
        show_no = self.show_var.get()
        customer_name = self.customer_name.get()

        if not show_no or not customer_name:
            messagebox.showwarning("Input Error", "Please select a show and enter your name")
            return

        conn = None
        try:
            conn = self.db_connect()
            cursor = conn.cursor()

            cursor.execute("SELECT seats FROM shows WHERE show_no = %s", (show_no,))
            seats = cursor.fetchone()[0]
            
            if seats <= 0:
                messagebox.showerror("Error", "No seats available for this show!")
                return

            cursor.execute("UPDATE shows SET seats = seats - 1 WHERE show_no = %s", (show_no,))
            cursor.execute("INSERT INTO reservations (customer_name, show_no) VALUES (%s, %s)",
                          (customer_name, show_no))
            
            conn.commit()
            messagebox.showinfo("Success", "Reservation successful!\nPlease collect your ticket.")
            self.customer_name.delete(0, 'end')
            self.load_shows()
            
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
            conn.rollback()
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def add_show_window(self):
        if not self.is_admin_logged_in:
            messagebox.showerror("Access Denied", "Admin login required to add shows!")
            return
            
        add_window = tk.Toplevel(self.root)
        add_window.title("Add New Show (Admin Only)")

        fields = ["Show Number:", "Show Time (HH:MM):", "Movie Name:", "Price ($):", "Seats:"]
        entries = []
        
        for i, field in enumerate(fields):
            tk.Label(add_window, text=field).grid(row=i, column=0, padx=5, pady=5)
            entry = tk.Entry(add_window)
            entry.grid(row=i, column=1, padx=5, pady=5)
            entries.append(entry)

        def save_show():
            show_data = [entry.get() for entry in entries]
            if not re.match(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$', show_data[1]):
                messagebox.showerror("Input Error", "Invalid time format. Use HH:MM.")
                return
            try:
                conn = self.db_connect()
                cursor = conn.cursor()
                
                cursor.execute("INSERT INTO shows VALUES (%s, %s, %s, %s, %s)",
                             (int(show_data[0]), show_data[1], show_data[2],
                             float(show_data[3]), int(show_data[4])))
                
                conn.commit()
                messagebox.showinfo("Success", "Show added successfully!")
                self.load_shows()
                add_window.destroy()
                
            except ValueError:
                messagebox.showerror("Input Error", "Please enter valid numbers for numeric fields")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
                conn.rollback()
            finally:
                if conn and conn.is_connected():
                    cursor.close()
                    conn.close()

        ttk.Button(add_window, text="Save", command=save_show).grid(row=len(fields), columnspan=2, pady=10)

    def delete_show(self):
        if not self.is_admin_logged_in:
            messagebox.showerror("Access Denied", "Admin login required to delete shows!")
            return

        show_no = simpledialog.askinteger("Delete Show", "Enter show number to delete:")
        if not show_no:
            return

        conn = None
        try:
            conn = self.db_connect()
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM reservations WHERE show_no = %s", (show_no,))
            if cursor.fetchone()[0] > 0:
                messagebox.showerror("Error", "Cannot delete show with existing reservations.")
                return

            cursor.execute("DELETE FROM shows WHERE show_no = %s", (show_no,))
            if cursor.rowcount == 0:
                messagebox.showwarning("Error", "Show not found!")
            else:
                conn.commit()
                messagebox.showinfo("Success", "Show deleted successfully!")
                self.load_shows()
                
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
            conn.rollback()
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def view_reservations(self):
        res_window = tk.Toplevel(self.root)
        res_window.title("Reservation History")

        columns = ("res_id", "customer", "show_no", "movie", "time", "date")
        tree = ttk.Treeview(res_window, columns=columns, show="headings")
        
        for col in columns:
            tree.heading(col, text=col.replace('_', ' ').title())
            tree.column(col, width=120, anchor="center")

        scroll_y = ttk.Scrollbar(res_window, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll_y.set)

        conn = None
        try:
            conn = self.db_connect()
            cursor = conn.cursor()
            cursor.execute("""SELECT r.reservation_id, r.customer_name, r.show_no, 
                            s.movie_name, s.show_time, r.reservation_date
                            FROM reservations r
                            JOIN shows s ON r.show_no = s.show_no""")
            
            for row in cursor.fetchall():
                tree.insert('', 'end', values=row)
                
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error: {err}")
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

        tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")

    def color(self, r, g, b):
        return f"#{r:02x}{g:02x}{b:02x}"

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieTicketSystem(root)
    root.mainloop()