
import tkinter as tk
from tkinter import messagebox

from tkinter import ttk
from database.connection import get_connection

from auth import register, login
from datetime import datetime
from decimal import Decimal
from bookings import create_booking
from bookings import cancel_booking
from tkinter import filedialog
from datetime import datetime, timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from urllib.parse import quote
from urllib.request import urlopen
from urllib.parse import quote
from bookings import cancel_expired_bookings
from io import BytesIO
from PIL import Image, ImageTk
from bookings import report_booking_payment
import os
from bookings import (report_deposit_payment, get_pending_deposit_bookings, confirm_booking_deposit)
from password_reset import generate_reset_code, verify_reset_code
from auth import register, login, hash_password
from database.connection import get_connection
from auth import check_password
from auth import hash_password
from auth import update_password


# ==============================
# UI CONFIGURATION
# ==============================

BG_COLOR = "#F2F5FA"
PRIMARY_COLOR = "#176B52"
DARK_COLOR = "#173D32"
WHITE = "#FFFFFF"


class BadmintonApp:

    
    def __init__(self, root):
        self.root = root
        self.root.title("Badminton Booking Software")

        # Main window size
        self.root.geometry("1100x750")
        self.root.minsize(1000, 650)
        self.root.resizable(True, True)

        self.root.configure(bg=BG_COLOR)
        self.reset_code = None
        self.reset_email = None
        self.reset_code_expiry = None

        # Do not automatically maximize the window
        # self.root.state("zoomed")

        self.current_user = None

        self.show_login()


    # ==============================
    # CLEAR OLD INTERFACE
    # ==============================

    def clear_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ==============================
    # CREATE INPUT FIELD
    # ==============================

    def create_entry(self, parent, label, show=None):
        tk.Label(
            parent,
            text=label,
            font=("Arial", 11, "bold"),
            bg=WHITE,
            fg=DARK_COLOR
        ).pack(anchor="w", pady=(12, 5))

        entry = tk.Entry(
            parent,
            font=("Arial", 12),
            show=show,
            bd=1,
            relief="solid"
        )
        entry.pack(fill="x", ipady=9)

        return entry

    # ==============================
    # LOGIN SCREEN
    # ==============================

    def show_login(self):
        self.clear_screen()

        container = tk.Frame(
            self.root,
            bg=WHITE,
            padx=55,
            pady=40
        )
        container.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=450
        )

        tk.Label(
            container,
            text="BADMINTON",
            font=("Arial", 25, "bold"),
            bg=WHITE,
            fg=PRIMARY_COLOR
        ).pack()

        tk.Label(
            container,
            text="BOOKING SOFTWARE",
            font=("Arial", 13, "bold"),
            bg=WHITE,
            fg=DARK_COLOR
        ).pack(pady=(0, 20))

        tk.Label(
            container,
            text="ACCOUNT LOGIN",
            font=("Arial", 17, "bold"),
            bg=WHITE,
            fg=DARK_COLOR
        ).pack(pady=10)

        self.email_entry = self.create_entry(
            container, "Email address"
        )

        self.password_entry = self.create_entry(
            container, "Password", show="*"
        )
        # Press Enter in the Email or Password field to log in
        self.email_entry.bind(
            "<Return>",
            lambda event: self.handle_login()
        )

        self.password_entry.bind(
            "<Return>",
            lambda event: self.handle_login()
        )
        self.email_entry.focus_set()
        tk.Button(
            container,
            text="LOG IN",
            font=("Arial", 12, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            activebackground=DARK_COLOR,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.handle_login
        ).pack(fill="x", pady=(25, 12), ipady=10)
        tk.Button(
             container,
            text="Forgot password?",
            font=("Arial", 10, "underline"),
            bg=WHITE,
            fg=PRIMARY_COLOR,
            relief="flat",
            cursor="hand2",
            command=self.show_forgot_password
        ).pack(pady=(2, 5))

        tk.Button(
            container,
            text="Don’t have an account? Register now",
            font=("Arial", 10),
            bg=WHITE,
            fg=PRIMARY_COLOR,
            relief="flat",
            cursor="hand2",
            command=self.show_register
        ).pack()

    
    def handle_login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if not email or not password:
            messagebox.showwarning(
                "Notice",
                "Please enter your email and password!"
            )
            return

        conn = None
        cursor = None

        try:
            conn = get_connection()

            if conn is None:
                raise Exception("Unable to connect to the database!")

            cursor = conn.cursor()

            cursor.execute(
                """
                SELECT *
                FROM users
                WHERE LOWER(email) = LOWER(?)
                """,
                (email,)
            )

            user = cursor.fetchone()

            if user is None:
                messagebox.showerror(
                    "Login failed",
                    "Email does not exist!"
                )
                return

            # Check password
            if not check_password(password, user.password_hash):
                messagebox.showerror(
                    "Login failed",
                    "Incorrect password!"
                )
                return

            # Convert pyodbc.Row to a dictionary
            columns = [column[0] for column in cursor.description]

            self.current_user = dict(zip(columns, user))

            print("Login successful:", self.current_user)

            messagebox.showinfo(
                "Success",
                "Login successful!"
            )

            # Navigate to the home page
            self.show_dashboard()

        except Exception as e:
            messagebox.showerror(
                "Login error",
                str(e)
            )
            print("LOGIN ERROR:", e)

        finally:
            if cursor:
                cursor.close()

            if conn:
                conn.close()
    def logout(self):
        # Clear the currently logged-in user information
        self.current_user = None

        # Return to the login screen
        self.show_login()
            
    def show_forgot_password(self):
        self.clear_screen()

        container = tk.Frame(
            self.root,
            bg=WHITE,
            padx=45,
            pady=35
        )

        container.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=470
        )

        tk.Label(
            container,
            text="PASSWORD RECOVERY",
            font=("Arial", 19, "bold"),
            bg=WHITE,
            fg=PRIMARY_COLOR
        ).pack(pady=10)

        tk.Label(
            container,
            text="Generate a 6-character verification code to reset your password",
            bg=WHITE,
            fg=DARK_COLOR,
            font=("Arial", 10)
        ).pack(pady=5)

        self.reset_email_entry = self.create_entry(
            container, "Email address"
        )

        tk.Button(
            container,
            text="GENERATE VERIFICATION CODE",
            bg=PRIMARY_COLOR,
            fg=WHITE,
            font=("Arial", 11, "bold"),
            relief="flat",
            cursor="hand2",
            command=self.handle_send_reset_code
        ).pack(fill="x", pady=15, ipady=8)

        self.reset_code_entry = self.create_entry(
            container, "Re-enter the 6-character verification code"
        )

        self.reset_password_entry = self.create_entry(
            container, "New password", show="*"
        )

        self.reset_confirm_entry = self.create_entry(
            container, "Confirm new password", show="*"
        )

        tk.Button(
            container,
            text="CONFIRM PASSWORD CHANGE",
            font=("Arial", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            activebackground=DARK_COLOR,
            activeforeground=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.handle_reset_password
        ).pack(fill="x", pady=15, ipady=10)

        tk.Button(
            container,
            text="Back to login",
            bg=WHITE,
            fg=PRIMARY_COLOR,
            relief="flat",
            cursor="hand2",
            command=self.show_login
        ).pack()
    
    
    
    def handle_reset_password(self):
        try:
            email = self.reset_email_entry.get().strip().lower()
            entered_code = self.reset_code_entry.get()
            new_password = self.reset_password_entry.get()
            confirm_password = self.reset_confirm_entry.get()

            # Check email
            if not email:
                messagebox.showwarning(
                    "Notice",
                    "Please enter your email address!"
                )
                return

            # Check whether the verification code has been sent
            if not getattr(self, "reset_code", None):
                messagebox.showwarning(
                    "Notice",
                    "Please generate a verification code first!"
                )
                return

            # Check whether the email matches the address that requested the code
            if email != getattr(self, "reset_email", ""):
                messagebox.showerror(
                    "Email mismatch",
                    "The email does not match the address used to request the verification code!"
                )
                return

            # Check verification code
            if not entered_code:
                messagebox.showwarning(
                    "Notice",
                    "Please enter the verification code!"
                )
                return

            # Case-sensitive comparison
            if entered_code != self.reset_code:
                messagebox.showerror(
                    "Incorrect verification code",
                    "The verification code is incorrect!\n"
                    "Please check each character."
                )
                return

            # Check password
            if not new_password:
                messagebox.showwarning(
                    "Notice",
                    "Please enter a new password!"
                )
                return

            if len(new_password) < 6:
                messagebox.showwarning(
                    "Invalid password",
                    "The password must contain at least 6 characters!"
                )
                return

            if new_password != confirm_password:
                messagebox.showerror(
                    "Error",
                    "Password confirmation does not match!"
                )
                return

            # Update password
            update_password(email, new_password)

            # Clear the verification code after the password is changed successfully
            self.reset_code = None
            self.reset_email = None

            messagebox.showinfo(
                "Success",
                "Password changed successfully!\n"
                "Please log in using your new password."
            )

            self.show_login()

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Không thể đổi mật khẩu:\n{error}"
            )

    
    def handle_send_reset_code(self):
        import secrets
        import string
        import re
        from datetime import datetime, timedelta
        from tkinter import messagebox
        from database.connection import get_connection

        try:
            email = self.reset_email_entry.get().strip().lower()

            if not email:
                messagebox.showwarning(
                    "Notice",
                    "Please enter your email address!"
                )
                return

            if not re.match(r"^[\w.+-]+@[\w-]+\.[\w.-]+$", email):
                messagebox.showerror(
                    "Invalid email",
                    "Please enter a valid email address!"
                )
                return

            # Check whether the email exists in SQL Server
            connection = get_connection()

            if connection is None:
                messagebox.showerror(
                    "Connection error",
                    "Unable to connect to SQL Server!"
                )
                return

            try:
                cursor = connection.cursor()
                cursor.execute(
                    "SELECT id FROM users WHERE LOWER(email) = ?",
                    (email,)
                )
                user = cursor.fetchone()
            finally:
                connection.close()

            if user is None:
                messagebox.showerror(
                    "Email not found",
                    "This email has not been registered!"
                )
                return

            # Generate a random 6-character code containing uppercase letters and numbers
            characters = string.ascii_uppercase + string.digits

            verification_code = ''.join(
                secrets.choice(characters) for _ in range(6)
            )

            # Save code and email
            self.reset_code = verification_code
            self.reset_email = email
            self.reset_code_expiry = (
                datetime.now() + timedelta(minutes=5)
            )

            # Display verification code
            messagebox.showinfo(
                "Your verification code",
                f"Verification code: {verification_code}\n\n"
                "Please re-enter these 6 characters exactly.\n"
                "The code is valid for 5 minutes."
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Không thể tạo mã xác nhận:\n{error}"
            )

    # ==============================
    # REGISTRATION SCREEN
    # ==============================

    def show_register(self):
        self.clear_screen()

        container = tk.Frame(
            self.root,
            bg=WHITE,
            padx=55,
            pady=30
        )
        container.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=500
        )

        tk.Label(
            container,
            text="CREATE AN ACCOUNT",
            font=("Arial", 20, "bold"),
            bg=WHITE,
            fg=PRIMARY_COLOR
        ).pack(pady=(0, 15))

        self.name_entry = self.create_entry(
            container, "Full name"
        )

        self.register_email_entry = self.create_entry(
            container, "Email"
        )

        self.register_password_entry = self.create_entry(
            container, "Password", show="*"
        )

        self.phone_entry = self.create_entry(
            container, "Phone number"
        )

        tk.Button(
            container,
            text="REGISTER",
            font=("Arial", 12, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.handle_register
        ).pack(fill="x", pady=(25, 12), ipady=10)

        tk.Button(
            container,
            text="Back to login",
            font=("Arial", 10),
            bg=WHITE,
            fg=PRIMARY_COLOR,
            relief="flat",
            cursor="hand2",
            command=self.show_login
        ).pack()

    # ==============================
    # REGISTRATION HANDLER
    # ==============================

    def handle_register(self):
        full_name = self.name_entry.get().strip()
        email = self.register_email_entry.get().strip()
        password = self.register_password_entry.get()
        phone = self.phone_entry.get().strip()

        if not full_name or not email or not password:
            messagebox.showwarning(
                "Notice",
                "Please enter your full name, email, and password!"
            )
            return

        if len(password) < 6:
            messagebox.showwarning(
                "Notice",
                "The password must contain at least 6 characters!"
            )
            return

        result = register(
            full_name,
            email,
            password,
            phone
        )

        if result:
            messagebox.showinfo(
                "Success",
                "Account registered successfully!"
            )
            self.show_login()
        else:
            messagebox.showerror(
                "Failed",
                "Registration failed. The email may already exist "
                "or a database connection error may have occurred."
            )

    def check_expired_bookings(self):
        try:
            cancel_expired_bookings()
        except Exception as error:
            print("Error checking expired bookings:", error)

        self.root.after(60000, self.check_expired_bookings)

    # ==============================
    # HOME PAGE AFTER LOGIN
    # ==============================

    
    def show_dashboard(self):
        self.clear_screen()
        cancel_expired_bookings()

        GREEN_DARK = "#123F35"
        GREEN = "#176B55"
        WHITE = "#FFFFFF"
        BG = "#F2F5F4"

        self.root.title("Badminton Booking Software")
        self.root.configure(bg=BG)
        self.root.state("zoomed")

        # HEADER
        header = tk.Frame(
            self.root,
            bg=GREEN_DARK,
            height=85
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🏸  BADMINTON BOOKING",
            font=("Arial", 23, "bold"),
            bg=GREEN_DARK,
            fg=WHITE
        ).pack(side="left", padx=28, pady=20)

        tk.Label(
            header,
            text="BADMINTON COURT MANAGEMENT AND BOOKING SYSTEM",
            font=("Arial", 10, "bold"),
            bg=GREEN_DARK,
            fg="#C5DED5"
        ).pack(side="right", padx=25)

        # MAIN
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True)

        # SIDEBAR
        sidebar = tk.Frame(
            main,
            bg=GREEN_DARK,
            width=245
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="FEATURES",
            font=("Arial", 12, "bold"),
            bg=GREEN_DARK,
            fg="#B8D6CB"
        ).pack(anchor="w", padx=22, pady=(28, 18))

        def menu_button(title, icon, command):
            tk.Button(
                sidebar,
                text=f"{icon}   {title}",
                font=("Segoe UI", 12, "bold"),
                bg=GREEN_DARK,
                fg=WHITE,
                activebackground=GREEN,
                activeforeground=WHITE,
                relief="flat",
                cursor="hand2",
                anchor="w",
                padx=22,
                pady=19,
                command=command
            ).pack(fill="x", padx=10, pady=3)

        menu_button(
            "HOME", "⌂",
            self.show_home_content
        )

        menu_button(
            "COURT LIST", "▦",
            self.show_courts_screen
        )

        if self.current_user["role"] == "user":
            menu_button(
            "BOOK A COURT", "＋",
            self.show_booking_screen
        )
        
        if self.current_user["role"] == "user":
            menu_button(
            "BOOKING HISTORY", "◷",
            self.show_booking_history
        )

        if self.current_user["role"] == "admin":
            menu_button(
                "SYSTEM ADMINISTRATION", "⚙",
                self.show_admin_dashboard
            )

        tk.Frame(
            sidebar,
            bg="#52766B",
            height=1
        ).pack(fill="x", padx=15, pady=18)

        menu_button(
            "LOG OUT", "↪",
            self.logout
        )
        

        # CONTENT FRAME
        self.content_frame = tk.Frame(
            main,
            bg=BG
        )
        self.content_frame.pack(
            side="left",
            fill="both",
            expand=True,
            padx=35,
            pady=30
        )
        # Display the home page immediately after login
        self.show_home_content()



    def show_home_content(self):
        self.clear_content()

        content = self.content_frame

        tk.Label(
            content,
            text="SYSTEM OVERVIEW",
            font=("Arial", 24, "bold"),
            bg="#F2F5F4",
            fg="#123F35"
        ).pack(anchor="w", pady=(5, 28))

        tk.Label(
            content,
            text=f"Hello, {self.current_user['full_name']}!",
            font=("Arial", 22, "bold"),
            bg="#F2F5F4",
            fg="#123F35"
        ).pack(anchor="w", pady=10)

        tk.Label(
            content,
            text=f"Role: {self.current_user['role'].upper()}",
            font=("Arial", 13, "bold"),
            bg="#F2F5F4",
            fg="#176B55"
        ).pack(anchor="w")

        tk.Label(
            content,
            text="Welcome to the badminton court booking system.",
            font=("Arial", 14),
            bg="#F2F5F4",
            fg="#64746F"
        ).pack(anchor="w", pady=25)

    def clear_content(self):
        """Clear only the content on the right, keeping the header and left menu unchanged."""
        if not hasattr(self, "content_frame") or not self.content_frame.winfo_exists():
            return
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def show_courts_screen(self):
        self.clear_content()

        content = self.content_frame

        BG = "#F2F5F4"
        GREEN_DARK = "#123F35"
        GREEN = "#176B55"
        WHITE = "#FFFFFF"

        # TITLE
        tk.Label(
            content,
            text="▦  BADMINTON COURT LIST",
            font=("Arial", 22, "bold"),
            bg=BG,
            fg=GREEN_DARK
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(
            content,
            text="Information about the courts currently in the system",
            font=("Arial", 12),
            bg=BG,
            fg="#64746F"
        ).pack(anchor="w", pady=(0, 20))

        # TABLE FRAME
        table_frame = tk.Frame(
            content,
            bg=WHITE,
            padx=15,
            pady=15
        )
        table_frame.pack(fill="both", expand=True)

        columns = (
            "id",
            "court_name",
            "facility",
            "address",
            "price",
            "status"
        )

        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=15
        )

        headings = {
            "id": "Court ID",
            "court_name": "Court name",
            "facility": "Facility",
            "address": "Address",
            "price": "Hourly rate",
            "status": "Status"
        }

        widths = {
            "id": 65,
            "court_name": 140,
            "facility": 170,
            "address": 180,
            "price": 130,
            "status": 130
        }

        for column in columns:
            table.heading(column, text=headings[column])
            table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table.yview
        )
        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # FETCH DATA FROM SQL SERVER
        connection = get_connection()

        if connection is None:
            messagebox.showerror(
                "Connection error",
                "Unable to connect to SQL Server!"
            )
            return

        try:
            cursor = connection.cursor()

            
            query = """
                SELECT
                    c.id,
                    c.court_name,
                    f.name,
                    f.address,
                    c.price_per_hour,
                    c.status,
                    CASE
                        WHEN c.status = 'maintenance' THEN N'Under maintenance'
                        WHEN EXISTS (
                            SELECT 1
                            FROM bookings b
                            WHERE b.court_id = c.id
                            AND b.status IN ('confirmed', 'pending_deposit')
                            AND b.start_time <= GETDATE()
                            AND b.end_time > GETDATE()
                        ) THEN N'Currently occupied'
                        WHEN EXISTS (
                            SELECT 1
                            FROM bookings b
                            WHERE b.court_id = c.id
                            AND b.status IN ('confirmed', 'pending_deposit')
                            AND b.start_time > GETDATE()
                        ) THEN N'Booked'
                        ELSE N'Available'
                    END AS booking_status
                FROM courts c
                INNER JOIN facilities f ON c.facility_id = f.id
                ORDER BY c.id
            """

            # EXECUTE SQL STATEMENT
            cursor.execute(query)

            # FETCH DATA
            courts = cursor.fetchall()

            for court in courts:
                price = f"{court[4]:,.0f} VND"

                if court[5] == "maintenance":
                    status = "Under maintenance"
                else:
                    status = court[6]

                table.insert(
                    "",
                    "end",
                    values=(
                        court[0],
                        court[1],
                        court[2],
                        court[3],
                        price,
                        status
                    )
                )

            if not courts:
                tk.Label(
                    content,
                    text="No badminton court data is available.",
                    font=("Arial", 12),
                    bg=BG,
                    fg="#64746F"
                ).pack(pady=10)

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Không thể tải danh sách sân:\n{error}"
            )

        finally:
            connection.close()


    # ==============================
    # COURT BOOKING SCREEN
    # ==============================

    def show_booking_screen(self):
        self.clear_content()

        header = tk.Frame(
            self.content_frame,
            bg=PRIMARY_COLOR,
            height=85
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="BADMINTON COURT BOOKING",
            font=("Arial", 21, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE
        ).pack(pady=25)

        content = tk.Frame(
            self.content_frame,
            bg=WHITE,
            padx=45,
            pady=25
        )
        content.place(
            relx=0.5,
            rely=0.55,
            anchor="center",
            width=570
        )

        tk.Label(
            content,
            text="Booking information",
            font=("Arial", 17, "bold"),
            bg=WHITE,
            fg=DARK_COLOR
        ).pack(pady=(0, 15))

        # Get the court list from SQL Server
        connection = get_connection()
        self.court_options = {}

        if connection is not None:
            try:
                cursor = connection.cursor()
                cursor.execute("""
                    SELECT id, court_name, price_per_hour
                    FROM courts
                    WHERE status = 'available'
                    ORDER BY id
                """)

                for row in cursor.fetchall():
                    court_id = row[0]
                    court_name = row[1]
                    price = Decimal(str(row[2]))

                    display = (
                        f"{court_id} - {court_name} "
                        f"({price:,.0f} VND/giờ)"
                    )

                    self.court_options[display] = court_id

            except Exception as error:
                messagebox.showerror(
                    "Error",
                    f"Không thể tải danh sách sân:\n{error}"
                )
            finally:
                connection.close()

        tk.Label(
            content,
            text="Select a court",
            font=("Arial", 11, "bold"),
            bg=WHITE,
            fg=DARK_COLOR
        ).pack(anchor="w", pady=(5, 5))

        self.court_var = tk.StringVar()

        self.court_combo = ttk.Combobox(
            content,
            textvariable=self.court_var,
            values=list(self.court_options.keys()),
            state="readonly",
            font=("Arial", 11)
        )
        self.court_combo.pack(fill="x", ipady=5)

        if self.court_options:
            self.court_combo.current(0)

        # Start date and time
        self.start_entry = self.create_entry(
            content,
            "Start time (DD/MM/YYYY HH:MM)"
        )
        self.start_entry.insert(
            0,
            datetime.now().strftime("%d/%m/%Y %H:%M")
        )

        # End date and time
        self.end_entry = self.create_entry(
            content,
            "End time (DD/MM/YYYY HH:MM)"
        )

        self.end_entry.insert(
            0,
            datetime.now().strftime("%d/%m/%Y %H:%M")
        )

        # Booking button
        tk.Button(
            content,
            text="CONFIRM BOOKING",
            font=("Arial", 12, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.handle_booking
        ).pack(fill="x", pady=(25, 10), ipady=10)

        tk.Button(
            content,
            text="BACK",
            font=("Arial", 10),
            bg=WHITE,
            fg=PRIMARY_COLOR,
            relief="flat",
            cursor="hand2",
            command=self.show_home_content
        ).pack(pady=5)

    # ==============================
    # BOOKING HANDLER
    # ==============================

    
    def handle_booking(self):
        try:
            court_display = self.court_combo.get()

            if not court_display:
                messagebox.showwarning(
                    "Notice",
                    "Please select a court!"
                )
                return

            court_id = self.court_options[court_display]

            start_time = datetime.strptime(
                self.start_entry.get().strip(),
                "%d/%m/%Y %H:%M"
            )

            end_time = datetime.strptime(
                self.end_entry.get().strip(),
                "%d/%m/%Y %H:%M"
            )

            if end_time <= start_time:
                messagebox.showwarning(
                    "Notice",
                    "The end time must be later than the start time!"
                )
                return

            if start_time < datetime.now():
                messagebox.showwarning(
                    "Notice",
                    "Bookings cannot be made in the past!"
                )
                return

            confirm = messagebox.askyesno(
                "Confirm booking",
                f"Court: {court_display}\n"
                f"Start: {start_time:%d/%m/%Y %H:%M}\n"
                f"End: {end_time:%d/%m/%Y %H:%M}\n\n"
                "Do you want to proceed with the booking?"
            )

            if not confirm:
                return

            # Create the booking and calculate the deposit
            result = create_booking(
                self.current_user["id"],
                court_id,
                start_time,
                end_time
            )

            self.show_payment_qr(result)

        except ValueError:
            messagebox.showerror(
                "Error",
                "Please enter the time in DD/MM/YYYY HH:MM format!"
            )

        except Exception as error:
            messagebox.showerror(
                "Unable to book the court",
                str(error)
            )

       
    
    def show_payment_qr(self, booking):
        """
        Display the deposit payment window using a VietQR code.
        Deposit = 50% of the total court rental fee.
        """

        # Bank account information
        bank_code = "VCB"
        account_number = "1033204128"
        account_name = "NGUYEN TRONG TAN"

        # Get booking information
        booking_id = booking["booking_id"]
        total_price = float(booking["total_price"])
        deposit_amount = float(booking["deposit_amount"])

        # Transfer description
        transfer_content = f"DATCOC SAN {booking_id}"

        # QR image path
        qr_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "QR.jpg"
        )

        # Check QR image
        if not os.path.exists(qr_path):
            messagebox.showerror(
                "Error",
                "QR.jpg file not found!"
            )
            return

        # Create payment window
        payment_window = tk.Toplevel(self.root)
        payment_window.title("DEPOSIT PAYMENT")
        payment_window.geometry("480x740")
        payment_window.resizable(False, False)
        payment_window.configure(bg="#FFFFFF")

        payment_window.transient(self.root)
        payment_window.grab_set()

        # Title
        tk.Label(
            payment_window,
            text="DEPOSIT PAYMENT",
            font=("Arial", 18, "bold"),
            fg="#176B55",
            bg="white"
        ).pack(pady=(12, 5))

        # Booking details
        info_frame = tk.Frame(
            payment_window,
            bg="#F2F7F5"
        )
        info_frame.pack(fill="x", padx=25, pady=10)

        tk.Label(
            info_frame,
            text=f"Booking ID: #{booking_id}",
            font=("Arial", 12, "bold"),
            bg="#F2F7F5",
            fg="#222222"
        ).pack(anchor="w", padx=15, pady=(12, 5))

        tk.Label(
            info_frame,
            text=f"Total court rental: {total_price:,.0f} VND",
            font=("Arial", 11),
            bg="#F2F7F5"
        ).pack(anchor="w", padx=15, pady=4)

        tk.Label(
            info_frame,
            text=f"Deposit (50%): {deposit_amount:,.0f} VND",
            font=("Arial", 12, "bold"),
            bg="#F2F7F5",
            fg="#D35400"
        ).pack(anchor="w", padx=15, pady=4)

        tk.Label(
            info_frame,
            text="Payment deadline: 15 minutes",
            font=("Arial", 11, "bold"),
            bg="#F2F7F5",
            fg="#C0392B"
        ).pack(anchor="w", padx=15, pady=(4, 12))

        # Bank information
        bank_frame = tk.Frame(
            payment_window,
            bg="white"
        )
        bank_frame.pack(fill="x", padx=25, pady=3)

        tk.Label(
            bank_frame,
            text="BANK: VIETCOMBANK",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#176B55"
        ).pack(pady=3)

        tk.Label(
            bank_frame,
            text=f"Account number: {account_number}",
            font=("Arial", 11),
            bg="white"
        ).pack(pady=3)

        tk.Label(
            bank_frame,
            text=f"Account holder: {account_name}",
            font=("Arial", 11),
            bg="white"
        ).pack(pady=3)

        tk.Label(
            bank_frame,
            text=f"Transfer description: {transfer_content}",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#D35400"
        ).pack(pady=5)

        # QR code display frame
        qr_frame = tk.Frame(
            payment_window,
            bg="white"
        )
        qr_frame.pack(pady=5)

        try:
            qr_image = Image.open(qr_path).convert("RGB")
            qr_image = qr_image.resize(
                (160, 160),
                Image.Resampling.LANCZOS
            )

            self.payment_qr_photo = ImageTk.PhotoImage(qr_image)

            tk.Label(
                qr_frame,
                image=self.payment_qr_photo,
                bg="white"
            ).pack()

        except Exception as e:
            messagebox.showerror(
                "QR code display error",
                str(e)
            )
            payment_window.destroy()
            return

        # Payment instructions
        
# ==========================================
# PAYMENT INSTRUCTIONS
# ==========================================
        tk.Label(
            payment_window,
            text=(
                "Vui lòng quét mã QR để chuyển khoản.\n"
                "Đơn đặt sân chỉ được xác nhận sau khi\n"
                "an administrator verifies the payment."
            ),
            font=("Arial", 9),
            fg="#555555",
            bg="white",
            justify="center"
        ).pack(pady=4)


        # ==========================================
        # CUSTOMER CONFIRMS TRANSFER
        # ==========================================
        def customer_payment_notice():
            try:
                report_booking_payment(booking_id)

                messagebox.showinfo(
                    "Payment notification",
                    f"Booking #{booking_id}\n\n"
                    "Đã ghi nhận thông báo chuyển khoản.\n"
                    "Please wait for an administrator to verify "
                    "and confirm the deposit.",
                    parent=payment_window
                )

                payment_window.destroy()

            except Exception as error:
                messagebox.showerror(
                    "Payment error",
                    str(error),
                    parent=payment_window
                )


        # ==========================================
        # CUSTOMER CANCELS BOOKING
        # ==========================================
        def customer_cancel_booking():
            confirm = messagebox.askyesno(
                "Cancel booking",
                "Are you sure you want to cancel this booking?",
                parent=payment_window
            )

            if not confirm:
                return

            result = cancel_booking(
                booking_id,
                self.current_user["id"]
            )

            if result:
                messagebox.showinfo(
                    "Notice",
                    "Booking cancelled successfully!",
                    parent=payment_window
                )
                payment_window.destroy()
            else:
                messagebox.showerror(
                    "Error",
                    "Unable to cancel the booking!",
                    parent=payment_window
                )


        # ==========================================
        # PAID BUTTON
        # ==========================================
        tk.Button(
            payment_window,
            text="✓ PAID",
            font=("Arial", 11, "bold"),
            bg="#176B55",
            fg="white",
            activebackground="#21866A",
            activeforeground="white",
            width=30,
            height=2,
            cursor="hand2",
            command=customer_payment_notice
        ).pack(pady=5)


        # ==========================================
        # CANCEL BOOKING BUTTON
        # ==========================================
        tk.Button(
            payment_window,
            text="✕ CANCEL BOOKING",
            font=("Arial", 10, "bold"),
            bg="#C0392B",
            fg="white",
            activebackground="#A93226",
            activeforeground="white",
            width=30,
            height=2,
            cursor="hand2",
            command=customer_cancel_booking
        ).pack(pady=5)


        # Do not allow the window to be closed using the X button
        # without confirming cancellation
        payment_window.protocol(
            "WM_DELETE_WINDOW",
            customer_cancel_booking
        )


        # Window close button
        tk.Button(
            payment_window,
            text="CLOSE",
            font=("Arial", 10, "bold"),
            bg="#176B55",
            fg="white",
            width=18,
            cursor="hand2",
            command=payment_window.destroy
        ).pack(pady=10)

        # Confirm payment button
        tk.Button(
            payment_window,
            text="✓ PAID",
            font=("Arial", 11, "bold"),
            bg="#176B55",
            fg="white",
            width=25,
            height=2,
            cursor="hand2",
            command=customer_payment_notice
        ).pack(pady=8)

        # Exit and cancel booking button
        tk.Button(
            payment_window,
            text="✕ EXIT – CANCEL BOOKING",
            font=("Arial", 10, "bold"),
            bg="#C0392B",
            fg="white",
            width=25,
            height=2,
            command=lambda: self.cancel_payment(
                booking_id, payment_window
            )
        ).pack(pady=5)

        # Clicking the X button on the window also cancels the booking
        payment_window.protocol(
            "WM_DELETE_WINDOW",
            lambda: self.cancel_payment(
                booking_id, payment_window
            )
        )

            # ==============================
            # BOOKING HISTORY SCREEN
            # ==============================

    def show_booking_history(self):
        self.clear_content()

        header = tk.Frame(
            self.content_frame,
            bg=PRIMARY_COLOR,
            height=85
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="BOOKING HISTORY",
            font=("Arial", 21, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE
        ).pack(pady=25)

        content = tk.Frame(
            self.content_frame,
            bg=BG_COLOR,
            padx=25,
            pady=20
        )
        content.pack(fill="both", expand=True)

        tk.Label(
            content,
            text="Your booking list",
            font=("Arial", 15, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(anchor="w", pady=(0, 15))

        columns = (
            "id",
            "court",
            "facility",
            "start",
            "end",
            "price",
            "status"
        )

        self.booking_table = ttk.Treeview(
            content,
            columns=columns,
            show="headings",
            height=12
        )

        headings = {
            "id": "Booking ID",
            "court": "Court name",
            "facility": "Facility",
            "start": "Start",
            "end": "End",
            "price": "Total amount",
            "status": "Status"
        }

        widths = {
            "id": 75,
            "court": 110,
            "facility": 150,
            "start": 145,
            "end": 145,
            "price": 110,
            "status": 110
        }

        for column in columns:
            self.booking_table.heading(
                column,
                text=headings[column]
            )
            self.booking_table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.booking_table.pack(
            fill="both",
            expand=True
        )

        self.load_booking_history()

        buttons = tk.Frame(
            content,
            bg=BG_COLOR
        )
        buttons.pack(pady=20)

        tk.Button(
            buttons,
            text="REFRESH",
            font=("Arial", 10, "bold"),
            bg="#2878B5",
            fg=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.load_booking_history
        ).pack(side="left", padx=8, ipadx=15, ipady=8)

        tk.Button(
            buttons,
            text="CANCEL SELECTED BOOKING",
            font=("Arial", 10, "bold"),
            bg="#C74747",
            fg=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.handle_cancel_booking
        ).pack(side="left", padx=8, ipadx=15, ipady=8)

        tk.Button(
            buttons,
            text="BACK",
            font=("Arial", 10, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            relief="flat",
            cursor="hand2",
            command=self.show_dashboard
        ).pack(side="left", padx=8, ipadx=15, ipady=8)

    # ==============================
    # LOAD BOOKING HISTORY
    # ==============================

    def load_booking_history(self):
        for item in self.booking_table.get_children():
            self.booking_table.delete(item)

        connection = get_connection()

        if connection is None:
            messagebox.showerror(
                "Connection error",
                "Unable to connect to SQL Server!"
            )
            return

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    b.id,
                    c.court_name,
                    f.name,
                    b.start_time,
                    b.end_time,
                    b.total_price,
                    b.status,
                    b.deposit_status
                FROM bookings b
                INNER JOIN courts c
                    ON b.court_id = c.id
                INNER JOIN facilities f
                    ON c.facility_id = f.id
                WHERE b.user_id = ?
                ORDER BY b.start_time DESC
            """, (self.current_user["id"],))

            bookings = cursor.fetchall()

            for booking in bookings:
                if booking[6] == "cancelled":
                    status = "Cancelled"

                elif booking[7] == "paid":
                    status = "Paid"

                elif booking[7] == "reported":
                    status = "Awaiting payment confirmation"

                elif booking[6] == "pending_deposit":
                    status = "Awaiting payment"

                else:
                    status = "Confirmed"

                self.booking_table.insert(
                    "",
                    "end",
                    values=(
                        booking[0],
                        booking[1],
                        booking[2],
                        booking[3].strftime("%d/%m/%Y %H:%M"),
                        booking[4].strftime("%d/%m/%Y %H:%M"),
                        f"{booking[5]:,.0f} VND",
                        status
                    )
                )

            if not bookings:
                messagebox.showinfo(
                    "Notice",
                    "You do not have any bookings yet!"
                )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Không thể tải lịch sử:\n{error}"
            )

        finally:
            connection.close()

    # ==============================
    # CANCEL COURT BOOKING
    # ==============================

    def handle_cancel_booking(self):
        selected = self.booking_table.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a booking to cancel!"
            )
            return

        values = self.booking_table.item(
            selected[0],
            "values"
        )

        booking_id = int(values[0])
        status = values[6]

        if status != "Confirmed":
            messagebox.showwarning(
                "Unable to cancel",
                "This booking has already been cancelled!"
            )
            return

        confirm = messagebox.askyesno(
            "Confirm cancellation",
            f"Are you sure you want to cancel booking "
            f"number {booking_id}?"
        )

        if not confirm:
            return

        result = cancel_booking(
            booking_id,
            self.current_user["id"]
        )

        if result:
            messagebox.showinfo(
                "Success",
                "Booking cancelled successfully!"
            )
            self.load_booking_history()
        else:
            messagebox.showerror(
                "Failed",
                "Unable to cancel lịch đặt sân.\n"
                "The booking may have already started, been cancelled "
                "or may not belong to your account."
            )

    # ==============================
    # ADMIN DASHBOARD
    # ==============================

 
    def show_admin_dashboard(self):
        if not self.current_user or self.current_user.get("role") != "admin":
            messagebox.showerror("Error", "You do not have permission to access this!")
            return

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="SYSTEM ADMINISTRATION",
            font=("Arial", 22, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=25)

        content = tk.Frame(self.content_frame, bg=BG_COLOR)
        content.pack(expand=True, fill="both", padx=30, pady=20)

        buttons = [
            ("USER MANAGEMENT", "#2878B5", "show_all_users_gui"),
            ("BOOKING MANAGEMENT", "#176B52", "show_all_bookings_gui"),
            ("CONFIRM DEPOSIT PAYMENT", "#D18B28", "show_pending_deposit_admin"),
            ("COURT MANAGEMENT", "#7B3FA1", "show_manage_courts"),
            ("FACILITY MANAGEMENT", "#D18B28", "show_manage_facilities"),
            ("REVENUE STATISTICS", "#287A55", "show_admin_statistics"),
            ("REVENUE CHART", "#2875A5", "show_revenue_chart"),
            ("REVENUE REPORT - EXPORT TO EXCEL", "#287A55", "show_revenue_report"),
        ]

        missing = []

        for index, (title, color, method_name) in enumerate(buttons):
            command = getattr(self, method_name, None)

            if not callable(command):
                missing.append(method_name)
                print("MISSING ADMIN FUNCTIONS:", method_name)
                continue

            row = index // 2
            col = index % 2

            tk.Button(
                content,
                text=title,
                font=("Arial", 11, "bold"),
                bg=color,
                fg="white",
                activebackground=DARK_COLOR,
                activeforeground="white",
                relief="flat",
                cursor="hand2",
                width=32,
                height=3,
                command=command
            ).grid(
                row=row,
                column=col,
                padx=12,
                pady=12,
                sticky="ew"
            )

        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        back_command = getattr(self, "show_home_content", None)

        if not callable(back_command):
            back_command = getattr(self, "show_dashboard", None)

        if callable(back_command):
            tk.Button(
                self.content_frame,
                text="BACK TO HOME",
                font=("Arial", 11, "bold"),
                bg="#777777",
                fg="white",
                command=back_command
            ).pack(pady=20, ipadx=20, ipady=8)

        if missing:
            print("\nMISSING ADMINISTRATION FUNCTIONS:")
            for name in missing:
                print("-", name)


    
    
    def handle_report_deposit(self, booking_id, payment_window):

        try:
            report_deposit_payment(booking_id)

            messagebox.showinfo(
                "Notice",
                "Đã gửi thông báo chuyển khoản!\n"
                "Please wait for an administrator to review and confirm it."
            )

            payment_window.destroy()

        except Exception as error:
            messagebox.showerror(
                "Payment error",
                str(error)
            )


        
    
    def show_pending_deposit_admin(self):
        if not self.current_user or self.current_user["role"] != "admin":
            messagebox.showerror("Error", "You do not have permission to access this!")
            return

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="CONFIRM DEPOSIT PAYMENT",
            font=("Arial", 21, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE
        ).pack(fill="x", ipady=20)

        content = tk.Frame(
            self.content_frame,
            bg=BG_COLOR,
            padx=20,
            pady=20
        )
        content.pack(fill="both", expand=True)

        columns = (
            "id", "customer", "phone", "court",
            "start", "end", "total", "deposit"
        )

        table = ttk.Treeview(
            content,
            columns=columns,
            show="headings",
            height=13
        )

        headings = {
            "id": "Order ID",
            "customer": "Customer",
            "phone": "Phone",
            "court": "Court name",
            "start": "Start",
            "end": "End",
            "total": "Court fee",
            "deposit": "Deposit"
        }

        widths = {
            "id": 65,
            "customer": 150,
            "phone": 110,
            "court": 120,
            "start": 150,
            "end": 150,
            "total": 120,
            "deposit": 120
        }

        for col in columns:
            table.heading(col, text=headings[col])
            table.column(
                col,
                width=widths[col],
                anchor="center"
            )

        table.pack(fill="both", expand=True)

        def format_datetime(value):
            if value is None:
                return ""

            if hasattr(value, "strftime"):
                return value.strftime("%d/%m/%Y %H:%M")

            return str(value)

        def load_pending(show_message=False):
            for item in table.get_children():
                table.delete(item)

            try:
                bookings = get_pending_deposit_bookings()

                for b in bookings:
                    table.insert(
                        "",
                        "end",
                        values=(
                            b[0],
                            b[1],
                            b[2],
                            b[4],
                            format_datetime(b[5]),
                            format_datetime(b[6]),
                            f"{float(b[7] or 0):,.0f} VND",
                            f"{float(b[8] or 0):,.0f} VND"
                        )
                    )

                if not bookings and show_message:
                    messagebox.showinfo(
                        "Notice",
                        "There are no bookings awaiting deposit confirmation!"
                    )

            except Exception as error:
                messagebox.showerror(
                    "List loading error",
                    str(error)
                )
                print("LOAD PENDING ERROR:", error)

        def approve_payment():
            selected = table.selection()

            if not selected:
                messagebox.showwarning(
                    "Notice",
                    "Please select an order to confirm!"
                )
                return

            values = table.item(selected[0], "values")
            booking_id = int(values[0])

            confirm = messagebox.askyesno(
                "Confirm payment",
                f"Have you checked and actually received the deposit "
                f"for booking #{booking_id}?"
            )

            if not confirm:
                return

            try:
                result = confirm_booking_deposit(booking_id)

                if result:
                    messagebox.showinfo(
                        "Success",
                        f"Deposit receipt confirmed for booking #{booking_id}!"
                    )
                    load_pending()
                else:
                    messagebox.showwarning(
                        "Unable to confirm",
                        "The booking is no longer awaiting payment "
                        "or has expired. Please refresh the list."
                    )
                    load_pending()

            except Exception as error:
                messagebox.showerror(
                    "Confirmation error",
                    str(error)
                )
                print("APPROVE PAYMENT ERROR:", error)

        button_frame = tk.Frame(content, bg=BG_COLOR)
        button_frame.pack(pady=15)

        tk.Button(
            button_frame,
            text="✓ CONFIRM DEPOSIT RECEIVED",
            font=("Arial", 11, "bold"),
            bg="#176B55",
            fg="white",
            cursor="hand2",
            command=approve_payment
        ).pack(side="left", padx=8, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="↻ REFRESH",
            font=("Arial", 11, "bold"),
            bg="#2878B5",
            fg="white",
            cursor="hand2",
            command=lambda: load_pending(True)
        ).pack(side="left", padx=8, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="BACK TO ADMIN",
            font=("Arial", 11, "bold"),
            bg="#777777",
            fg="white",
            cursor="hand2",
            command=self.show_admin_dashboard
        ).pack(side="left", padx=8, ipadx=15, ipady=8)

        load_pending()


    def show_admin_statistics(self):
        if self.current_user["role"] != "admin":
            messagebox.showerror(
                "Notice",
                "You do not have permission to access this feature!"
            )
            return

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="REVENUE STATISTICS",
            font=("Arial", 22, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=25)

        conn = None
        cursor = None

        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Total revenue from confirmed bookings
            cursor.execute("""
                SELECT ISNULL(SUM(total_price), 0)
                FROM bookings
                WHERE status = 'confirmed'
            """)
            total_revenue = cursor.fetchone()[0]

            # Revenue for the day
            cursor.execute("""
                SELECT ISNULL(SUM(total_price), 0)
                FROM bookings
                WHERE status = 'confirmed'
                  AND CAST(start_time AS DATE) = CAST(GETDATE() AS DATE)
            """)
            today_revenue = cursor.fetchone()[0]

            # Total number of confirmed bookings
            cursor.execute("""
                SELECT COUNT(*)
                FROM bookings
                WHERE status = 'confirmed'
            """)
            total_bookings = cursor.fetchone()[0]

            # Total users
            cursor.execute("""
                SELECT COUNT(*)
                FROM users
                WHERE role = 'user'
            """)
            total_users = cursor.fetchone()[0]

            # Total courts
            cursor.execute("""
                SELECT COUNT(*)
                FROM courts
            """)
            total_courts = cursor.fetchone()[0]

            # Total facilities
            cursor.execute("""
                SELECT COUNT(*)
                FROM facilities
            """)
            total_facilities = cursor.fetchone()[0]

            content = tk.Frame(self.content_frame, bg=BG_COLOR)
            content.pack(fill="both", expand=True, padx=40, pady=10)

            def create_stat_card(parent, title, value, color):
                card = tk.Frame(
                    parent,
                    bg="white",
                    highlightbackground="#DDDDDD",
                    highlightthickness=1
                )

                tk.Label(
                    card,
                    text=title,
                    font=("Arial", 12, "bold"),
                    bg="white",
                    fg="#555555"
                ).pack(pady=(18, 8))

                tk.Label(
                    card,
                    text=value,
                    font=("Arial", 19, "bold"),
                    bg="white",
                    fg=color
                ).pack(pady=(5, 20))

                return card

            # Revenue statistics row
            revenue_frame = tk.Frame(content, bg=BG_COLOR)
            revenue_frame.pack(fill="x", pady=10)

            create_stat_card(
                revenue_frame,
                "TOTAL REVENUE",
                f"{total_revenue:,.0f} VND",
                "#287A55"
            ).pack(side="left", fill="both", expand=True, padx=8)

            create_stat_card(
                revenue_frame,
                "TODAY'S REVENUE",
                f"{today_revenue:,.0f} VND",
                "#D18B28"
            ).pack(side="left", fill="both", expand=True, padx=8)

            # Activity statistics row
            activity_frame = tk.Frame(content, bg=BG_COLOR)
            activity_frame.pack(fill="x", pady=10)

            create_stat_card(
                activity_frame,
                "BOOKINGS",
                str(total_bookings),
                "#2875A5"
            ).pack(side="left", fill="both", expand=True, padx=8)

            create_stat_card(
                activity_frame,
                "USERS",
                str(total_users),
                "#8E44AD"
            ).pack(side="left", fill="both", expand=True, padx=8)

            # Facility statistics row
            facility_frame = tk.Frame(content, bg=BG_COLOR)
            facility_frame.pack(fill="x", pady=10)

            create_stat_card(
                facility_frame,
                "TOTAL COURTS",
                str(total_courts),
                "#287A55"
            ).pack(side="left", fill="both", expand=True, padx=8)

            create_stat_card(
                facility_frame,
                "TOTAL FACILITIES",
                str(total_facilities),
                "#D18B28"
            ).pack(side="left", fill="both", expand=True, padx=8)

        except Exception as e:
            messagebox.showerror(
                "Statistics error",
                f"Không thể tải dữ liệu thống kê:\n{e}"
            )

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

        tk.Button(
            self.content_frame,
            text="BACK",
            font=("Arial", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            command=self.show_admin_dashboard
        ).pack(pady=15, ipadx=20, ipady=8)
    
    def show_revenue_report(self):
        if self.current_user["role"] != "admin":
            messagebox.showerror(
                "Notice",
                "You do not have permission to access this feature!"
            )
            return

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="REVENUE REPORT",
            font=("Arial", 22, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=20)

        # Date range selection area
        filter_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        filter_frame.pack(fill="x", padx=30, pady=10)

        tk.Label(
            filter_frame,
            text="From date (YYYY-MM-DD):",
            font=("Arial", 10, "bold"),
            bg=BG_COLOR
        ).grid(row=0, column=0, padx=5, pady=5)

        start_entry = tk.Entry(
            filter_frame,
            font=("Arial", 11),
            width=15
        )
        start_entry.grid(row=0, column=1, padx=5)

        tk.Label(
            filter_frame,
            text="To date (YYYY-MM-DD):",
            font=("Arial", 10, "bold"),
            bg=BG_COLOR
        ).grid(row=0, column=2, padx=5)

        end_entry = tk.Entry(
            filter_frame,
            font=("Arial", 11),
            width=15
        )
        end_entry.grid(row=0, column=3, padx=5)

        today = datetime.now().date()
        first_day = today.replace(day=1)

        start_entry.insert(0, first_day.strftime("%Y-%m-%d"))
        end_entry.insert(0, today.strftime("%Y-%m-%d"))

        # Data table
        table_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        table_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        columns = (
            "id",
            "customer",
            "court",
            "start",
            "end",
            "price",
            "status"
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "id": "Booking ID",
            "customer": "Customer",
            "court": "Court name",
            "start": "Start",
            "end": "End",
            "price": "Amount",
            "status": "Status"
        }

        widths = {
            "id": 80,
            "customer": 150,
            "court": 100,
            "start": 150,
            "end": 150,
            "price": 120,
            "status": 100
        }

        for col in columns:
            tree.heading(col, text=headings[col])
            tree.column(
                col,
                width=widths[col],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Summary area
        summary_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        summary_frame.pack(fill="x", padx=30, pady=10)

        revenue_label = tk.Label(
            summary_frame,
            text="TOTAL REVENUE: 0 VND",
            font=("Arial", 14, "bold"),
            bg=BG_COLOR,
            fg="#287A55"
        )
        revenue_label.pack(side="left", padx=10)

        count_label = tk.Label(
            summary_frame,
            text="BOOKINGS: 0",
            font=("Arial", 14, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        )
        count_label.pack(side="right", padx=10)

        # Save the current data for Excel export
        self.report_data = []
        self.report_start_date = ""
        self.report_end_date = ""

        def load_report():
            try:
                start_date = datetime.strptime(
                    start_entry.get().strip(),
                    "%Y-%m-%d"
                ).date()

                end_date = datetime.strptime(
                    end_entry.get().strip(),
                    "%Y-%m-%d"
                ).date()

                if start_date > end_date:
                    messagebox.showwarning(
                        "Notice",
                        "The start date cannot be later than the end date!"
                    )
                    return

                conn = None
                cursor = None

                try:
                    conn = get_connection()
                    cursor = conn.cursor()

                    cursor.execute("""
                        SELECT
                            b.id,
                            u.full_name,
                            c.court_name,
                            b.start_time,
                            b.end_time,
                            b.total_price,
                            b.status
                        FROM bookings b
                        INNER JOIN users u
                            ON b.user_id = u.id
                        INNER JOIN courts c
                            ON b.court_id = c.id
                        WHERE b.start_time >= ?
                          AND b.start_time < ?
                        ORDER BY b.start_time DESC
                    """, (
                        start_date,
                        end_date + timedelta(days=1)
                    ))

                    rows = cursor.fetchall()

                    tree.delete(*tree.get_children())

                    self.report_data = []
                    total_revenue = 0

                    for row in rows:
                        data = {
                            "id": row[0],
                            "customer": row[1],
                            "court": row[2],
                            "start": row[3],
                            "end": row[4],
                            "price": float(row[5] or 0),
                            "status": row[6]
                        }

                        self.report_data.append(data)

                        tree.insert(
                            "",
                            "end",
                            values=(
                                data["id"],
                                data["customer"],
                                data["court"],
                                data["start"].strftime("%Y-%m-%d %H:%M"),
                                data["end"].strftime("%Y-%m-%d %H:%M"),
                                f"{data['price']:,.0f} VND",
                                data["status"]
                            )
                        )

                        if data["status"] == "confirmed":
                            total_revenue += data["price"]

                    self.report_start_date = start_date
                    self.report_end_date = end_date

                    revenue_label.config(
                        text=f"TOTAL REVENUE: {total_revenue:,.0f} VND"
                    )

                    count_label.config(
                        text=f"BOOKINGS: {len(rows)}"
                    )

                finally:
                    if cursor:
                        cursor.close()
                    if conn:
                        conn.close()

            except ValueError:
                messagebox.showerror(
                    "Date error",
                    "Please enter the date in YYYY-MM-DD format!"
                )

            except Exception as e:
                messagebox.showerror(
                    "Report error",
                    f"Không thể tải báo cáo:\n{e}"
                )

        # Filter data button
        tk.Button(
            filter_frame,
            text="FILTER DATA",
            font=("Arial", 10, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            command=load_report
        ).grid(row=0, column=4, padx=10, ipadx=10, ipady=5)

        def export_excel():
            if not self.report_data:
                messagebox.showwarning(
                    "Notice",
                    "There is no data to export to Excel!"
                )
                return

            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel Workbook", "*.xlsx")],
                initialfile="Bao_cao_doanh_thu.xlsx"
            )

            if not file_path:
                return

            try:
                workbook = Workbook()
                sheet = workbook.active
                sheet.title = "Bao cao doanh thu"

                sheet.merge_cells("A1:G1")
                sheet["A1"] = "BADMINTON COURT REVENUE REPORT"
                sheet["A1"].font = Font(
                    bold=True,
                    size=16,
                    color="FFFFFF"
                )
                sheet["A1"].fill = PatternFill(
                    "solid",
                    fgColor="287A55"
                )
                sheet["A1"].alignment = Alignment(
                    horizontal="center"
                )

                sheet.merge_cells("A2:G2")
                sheet["A2"] = (
                    f"Time: "
                    f"{self.report_start_date} to "
                    f"{self.report_end_date}"
                )
                sheet["A2"].alignment = Alignment(
                    horizontal="center"
                )

                headers = [
                    "Booking ID",
                    "Customer",
                    "Court name",
                    "Start time",
                    "End time",
                    "Amount (VND)",
                    "Status"
                ]

                for col, header in enumerate(headers, start=1):
                    cell = sheet.cell(row=4, column=col)
                    cell.value = header
                    cell.font = Font(
                        bold=True,
                        color="FFFFFF"
                    )
                    cell.fill = PatternFill(
                        "solid",
                        fgColor="287A55"
                    )
                    cell.alignment = Alignment(
                        horizontal="center"
                    )

                total_revenue = 0

                for index, item in enumerate(
                    self.report_data,
                    start=5
                ):
                    values = [
                        item["id"],
                        item["customer"],
                        item["court"],
                        item["start"].strftime("%Y-%m-%d %H:%M"),
                        item["end"].strftime("%Y-%m-%d %H:%M"),
                        item["price"],
                        item["status"]
                    ]

                    for col, value in enumerate(values, start=1):
                        sheet.cell(
                            row=index,
                            column=col,
                            value=value
                        )

                    if item["status"] == "confirmed":
                        total_revenue += item["price"]

                summary_row = len(self.report_data) + 6

                sheet.cell(
                    row=summary_row,
                    column=5,
                    value="TOTAL REVENUE:"
                ).font = Font(bold=True)

                sheet.cell(
                    row=summary_row,
                    column=6,
                    value=total_revenue
                ).font = Font(bold=True, color="287A55")

                widths = [15, 25, 20, 22, 22, 22, 15]

                for index, width in enumerate(widths, start=1):
                    sheet.column_dimensions[
                        get_column_letter(index)
                    ].width = width

                workbook.save(file_path)

                messagebox.showinfo(
                    "Success",
                    f"Đã xuất báo cáo Excel:\n{file_path}"
                )

            except Exception as e:
                messagebox.showerror(
                    "Excel export error",
                    f"Không thể xuất file:\n{e}"
                )

        # Action buttons
        button_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        button_frame.pack(pady=15)

        tk.Button(
            button_frame,
            text="EXPORT TO EXCEL",
            font=("Arial", 11, "bold"),
            bg="#287A55",
            fg="white",
            command=export_excel
        ).pack(side="left", padx=10, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="BACK",
            font=("Arial", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            command=self.show_admin_dashboard
        ).pack(side="left", padx=10, ipadx=15, ipady=8)

        # Automatically load the current month report
        load_report()

    # ==============================
    # FACILITY MANAGEMENT
    # ==============================

    def show_manage_facilities(self):
        self.clear_content()

        tk.Label(
            self.content_frame,
            text="FACILITY MANAGEMENT",
            font=("Arial", 20, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=15)

        columns = ("id", "name", "address", "phone", "description")

        self.facility_tree = ttk.Treeview(
            self.content_frame,
            columns=columns,
            show="headings",
            height=12
        )

        headings = {
            "id": "Facility ID",
            "name": "Facility name",
            "address": "Address",
            "phone": "Phone number",
            "description": "Description"
        }

        widths = {
            "id": 80,
            "name": 180,
            "address": 220,
            "phone": 130,
            "description": 250
        }

        for column in columns:
            self.facility_tree.heading(
                column,
                text=headings[column]
            )
            self.facility_tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.facility_tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.load_facilities_admin()

        button_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        button_frame.pack(pady=15)

        tk.Button(
            button_frame,
            text="ADD FACILITY",
            bg="#176B52",
            fg="white",
            command=self.show_add_facility
        ).pack(side="left", padx=5, ipadx=12, ipady=8)

        tk.Button(
            button_frame,
            text="EDIT FACILITY",
            bg="#2878B5",
            fg="white",
            command=self.show_edit_facility
        ).pack(side="left", padx=5, ipadx=12, ipady=8)

        tk.Button(
            button_frame,
            text="DELETE FACILITY",
            bg="#C74747",
            fg="white",
            command=self.delete_facility
        ).pack(side="left", padx=5, ipadx=12, ipady=8)

        tk.Button(
            button_frame,
            text="REFRESH",
            bg="#777777",
            fg="white",
            command=self.load_facilities_admin
        ).pack(side="left", padx=5, ipadx=12, ipady=8)

        tk.Button(
            button_frame,
            text="BACK",
            bg="#555555",
            fg="white",
            command=self.show_admin_dashboard
        ).pack(side="left", padx=5, ipadx=12, ipady=8)

    # ==============================
    # DISPLAY FACILITY LIST
    # ==============================

    def load_facilities_admin(self):
        for item in self.facility_tree.get_children():
            self.facility_tree.delete(item)

        conn = get_connection()

        if conn is None:
            messagebox.showerror("Error", "Unable to connect to the database!")
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, name, address, phone, description
                FROM facilities
                ORDER BY id
            """)

            for row in cursor.fetchall():
                self.facility_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2] or "",
                        row[3] or "",
                        row[4] or ""
                    )
                )

        except Exception as e:
            messagebox.showerror("Error", str(e))

        finally:
            conn.close()

    # ==============================
    # ADD FACILITY
    # ==============================

    def show_add_facility(self):
        window = tk.Toplevel(self.root)
        window.title("Add facility")
        window.geometry("420x430")
        window.configure(bg=BG_COLOR)

        tk.Label(
            window,
            text="ADD NEW FACILITY",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR
        ).pack(pady=15)

        fields = {}

        for label in [
            "Facility name",
            "Address",
            "Phone number",
            "Description"
        ]:
            tk.Label(window, text=label, bg=BG_COLOR).pack()
            entry = tk.Entry(window, width=42)
            entry.pack(pady=5)
            fields[label] = entry

        def save_facility():
            name = fields["Facility name"].get().strip()
            address = fields["Address"].get().strip()
            phone = fields["Phone number"].get().strip()
            description = fields["Description"].get().strip()

            if not name or not address:
                messagebox.showwarning(
                    "Missing information",
                    "Facility name and address cannot be empty!"
                )
                return

            conn = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Unable to connect to the database!")

                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO facilities
                        (name, address, phone, description)
                    VALUES (?, ?, ?, ?)
                """, (name, address, phone, description))

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "New facility added!"
                )

                window.destroy()
                self.load_facilities_admin()

            except Exception as e:
                if conn:
                    conn.rollback()
                messagebox.showerror("Error", str(e))

            finally:
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="SAVE FACILITY",
            bg=PRIMARY_COLOR,
            fg="white",
            command=save_facility
        ).pack(pady=20, ipadx=25, ipady=8)
    
    def get_monthly_revenue(self):
        conn = None
        cursor = None

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    YEAR(start_time) AS booking_year,
                    MONTH(start_time) AS booking_month,
                    SUM(total_price) AS revenue
                FROM bookings
                WHERE status = 'confirmed'
                  AND start_time >= DATEADD(
                      MONTH,
                      -5,
                      DATEFROMPARTS(
                          YEAR(GETDATE()),
                          MONTH(GETDATE()),
                          1
                      )
                  )
                  AND start_time < DATEADD(
                      MONTH,
                      1,
                      DATEFROMPARTS(
                          YEAR(GETDATE()),
                          MONTH(GETDATE()),
                          1
                      )
                  )
                GROUP BY
                    YEAR(start_time),
                    MONTH(start_time)
                ORDER BY
                    booking_year,
                    booking_month
            """)

            rows = cursor.fetchall()

            revenue_data = {}

            for row in rows:
                key = (int(row[0]), int(row[1]))
                revenue_data[key] = float(row[2] or 0)

            return revenue_data

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()


    def show_revenue_chart(self):
        if self.current_user["role"] != "admin":
            messagebox.showerror(
                "Notice",
                "You do not have permission to access this feature!"
            )
            return

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="MONTHLY REVENUE CHART",
            font=("Arial", 21, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=20)

        try:
            revenue_data = self.get_monthly_revenue()

            from datetime import date

            current_date = date.today()
            months = []

            for i in range(5, -1, -1):
                month_index = current_date.month - i
                year = current_date.year

                while month_index <= 0:
                    month_index += 12
                    year -= 1

                revenue = revenue_data.get(
                    (year, month_index),
                    0
                )

                months.append({
                    "label": f"T{month_index}/{year}",
                    "revenue": revenue
                })

            chart_frame = tk.Frame(
                self.content_frame,
                bg="white",
                highlightbackground="#DDDDDD",
                highlightthickness=1
            )
            chart_frame.pack(
                fill="both",
                expand=True,
                padx=30,
                pady=10
            )

            tk.Label(
                chart_frame,
                text="REVENUE (VND)",
                font=("Arial", 12, "bold"),
                bg="white",
                fg=DARK_COLOR
            ).pack(pady=10)

            canvas = tk.Canvas(
                chart_frame,
                bg="white",
                height=400,
                highlightthickness=0
            )
            canvas.pack(fill="both", expand=True, padx=15, pady=10)

            def draw_chart(event=None):
                canvas.delete("all")

                width = canvas.winfo_width()
                height = canvas.winfo_height()

                if width < 200:
                    return

                left = 80
                right = width - 35
                top = 35
                bottom = height - 65

                chart_height = bottom - top
                chart_width = right - left

                max_revenue = max(
                    [item["revenue"] for item in months] + [1]
                )

                # Round the maximum value for readability
                max_revenue = max_revenue * 1.2

                # Vertical and horizontal axes
                canvas.create_line(
                    left, top, left, bottom,
                    fill="#555555", width=2
                )

                canvas.create_line(
                    left, bottom, right, bottom,
                    fill="#555555", width=2
                )

                # Grid lines
                for i in range(6):
                    value = max_revenue * i / 5
                    y = bottom - chart_height * i / 5

                    canvas.create_line(
                        left, y, right, y,
                        fill="#E5E5E5"
                    )

                    canvas.create_text(
                        left - 10,
                        y,
                        text=f"{value / 1000000:.1f}tr",
                        anchor="e",
                        font=("Arial", 9),
                        fill="#555555"
                    )

                slot_width = chart_width / 6
                bar_width = min(45, slot_width * 0.55)

                points = []

                for i, item in enumerate(months):
                    x = left + slot_width * (i + 0.5)

                    revenue = item["revenue"]

                    bar_height = (
                        revenue / max_revenue
                    ) * chart_height

                    y = bottom - bar_height

                    # Revenue bar
                    canvas.create_rectangle(
                        x - bar_width / 2,
                        y,
                        x + bar_width / 2,
                        bottom,
                        fill="#287A55",
                        outline=""
                    )

                    # Value labels on bars
                    canvas.create_text(
                        x,
                        max(top + 10, y - 12),
                        text=f"{revenue:,.0f}",
                        font=("Arial", 8, "bold"),
                        fill="#287A55"
                    )

                    # Month labels
                    canvas.create_text(
                        x,
                        bottom + 20,
                        text=item["label"],
                        font=("Arial", 9),
                        fill="#333333"
                    )

                    points.append((x, y))

                # Revenue line
                if len(points) > 1:
                    for i in range(len(points) - 1):
                        canvas.create_line(
                            points[i][0],
                            points[i][1],
                            points[i + 1][0],
                            points[i + 1][1],
                            fill="#D18B28",
                            width=3
                        )

                # Legend
                canvas.create_rectangle(
                    left,
                    10,
                    left + 12,
                    22,
                    fill="#287A55",
                    outline=""
                )

                canvas.create_text(
                    left + 20,
                    16,
                    text="Doanh thu",
                    anchor="w",
                    font=("Arial", 9),
                    fill="#333333"
                )

            canvas.bind("<Configure>", draw_chart)

            total_revenue = sum(
                item["revenue"] for item in months
            )

            tk.Label(
                self.content_frame,
                text=f"Total revenue for 6 months: {total_revenue:,.0f} VND",
                font=("Arial", 13, "bold"),
                bg=BG_COLOR,
                fg="#287A55"
            ).pack(pady=8)

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Không thể hiển thị biểu đồ:\n{e}"
            )

        tk.Button(
            self.content_frame,
            text="BACK",
            font=("Arial", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            command=self.show_admin_dashboard
        ).pack(pady=12, ipadx=20, ipady=8)

    # ==============================
    # EDIT FACILITY
    # ==============================

    def show_edit_facility(self):
        selected = self.facility_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a facility to edit!"
            )
            return

        values = self.facility_tree.item(
            selected[0], "values"
        )

        facility_id = int(values[0])

        window = tk.Toplevel(self.root)
        window.title("Edit facility")
        window.geometry("420x430")
        window.configure(bg=BG_COLOR)

        tk.Label(
            window,
            text="UPDATE FACILITY",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR
        ).pack(pady=15)

        labels = [
            "Facility name",
            "Address",
            "Phone number",
            "Description"
        ]

        fields = {}

        for index, label in enumerate(labels):
            tk.Label(window, text=label, bg=BG_COLOR).pack()

            entry = tk.Entry(window, width=42)
            entry.insert(0, values[index + 1])
            entry.pack(pady=5)

            fields[label] = entry

        def update_facility():
            name = fields["Facility name"].get().strip()
            address = fields["Address"].get().strip()
            phone = fields["Phone number"].get().strip()
            description = fields["Description"].get().strip()

            if not name or not address:
                messagebox.showwarning(
                    "Missing information",
                    "Facility name and address cannot be empty!"
                )
                return

            conn = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Unable to connect to the database!")

                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE facilities
                    SET name = ?,
                        address = ?,
                        phone = ?,
                        description = ?
                    WHERE id = ?
                """, (
                    name,
                    address,
                    phone,
                    description,
                    facility_id
                ))

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "Facility updated!"
                )

                window.destroy()
                self.load_facilities_admin()

            except Exception as e:
                if conn:
                    conn.rollback()
                messagebox.showerror("Error", str(e))

            finally:
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="UPDATE",
            bg=PRIMARY_COLOR,
            fg="white",
            command=update_facility
        ).pack(pady=20, ipadx=25, ipady=8)

    # ==============================
    # DELETE FACILITY
    # ==============================

    def delete_facility(self):
        selected = self.facility_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a facility to delete!"
            )
            return

        values = self.facility_tree.item(
            selected[0], "values"
        )

        facility_id = values[0]

        confirm = messagebox.askyesno(
            "Confirmation",
            f"Are you sure you want to delete facility {values[1]}?"
        )

        if not confirm:
            return

        conn = get_connection()

        if conn is None:
            messagebox.showerror(
                "Error",
                "Unable to connect to the database!"
            )
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT COUNT(*)
                FROM dbo.courts
                WHERE facility_id = ?
            """, (int(facility_id),))

            court_count = cursor.fetchone()[0]

            if court_count > 0:
                messagebox.showwarning(
                    "Unable to delete",
                    "The facility still has courts assigned to it. "
                    "Please manage those courts before deleting the facility!"
                )
                return

            cursor.execute(
                "DELETE FROM dbo.facilities WHERE id = ?",
                (facility_id,)
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Facility deleted!"
            )

            self.load_facilities_admin()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", str(e))

        finally:
            conn.close()

    def show_all_users_gui(self):
        self.clear_content()

        tk.Label(
            self.content_frame,
            text="USER LIST",
            font=("Arial", 20, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=20)

        container = tk.Frame(self.content_frame, bg=BG_COLOR)
        container.pack(fill="both", expand=True, padx=20, pady=10)

        columns = ("id", "full_name", "email", "phone", "role")

        tree = ttk.Treeview(
            container,
            columns=columns,
            show="headings"
        )
        self.user_tree = tree
        tree.heading("id", text="ID")
        tree.heading("full_name", text="Full name")
        tree.heading("email", text="Email")
        tree.heading("phone", text="Phone number")
        tree.heading("role", text="Role")

        tree.column("id", width=50, anchor="center")
        tree.column("full_name", width=180)
        tree.column("email", width=230)
        tree.column("phone", width=130)
        tree.column("role", width=100, anchor="center")

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=tree.yview
        )
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, full_name, email, phone, role
                FROM users
                ORDER BY id DESC
            """)

            users = cursor.fetchall()

            for user in users:
                tree.insert(
                    "",
                    "end",
                    values=(
                        user[0],
                        user[1],
                        user[2],
                        user[3],
                        user[4]
                    )
                )

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Không thể tải danh sách người dùng:\n{e}"
            )

        finally:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()

        
        button_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        button_frame.pack(pady=15)


        # ADD USER BUTTON
        tk.Button(
            button_frame,
            text="+ ADD USER",
            font=("Arial", 11, "bold"),
            bg="#176B55",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.add_user_gui
        ).pack(side="left", padx=8, ipadx=12, ipady=8)

        # DELETE USERS BUTTON
        tk.Button(
            button_frame,
            text="✕ DELETE USERS",
            font=("Arial", 11, "bold"),
            bg="#C0392B",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.delete_user_gui
        ).pack(side="left", padx=8, ipadx=12, ipady=8)


        tk.Button(
            button_frame,
            text="CHANGE ROLE",
            font=("Arial", 11, "bold"),
            bg="#D18B28",
            fg="white",
            command=self.change_user_role
        ).pack(side="left", padx=10, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="UPDATE INFORMATION",
            font=("Arial", 11, "bold"),
            bg="#287A55",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.update_user_info
        ).pack(side="left", padx=10, ipadx=15, ipady=8)


        tk.Button(
            button_frame,
            text="REFRESH",
            font=("Arial", 11, "bold"),
            bg="#287A55",
            fg="white",
            command=self.show_all_users_gui
        ).pack(side="left", padx=10, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="BACK",
            font=("Arial", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg="white",
            command=self.show_admin_dashboard
        ).pack(side="left", padx=10, ipadx=15, ipady=8)


    def change_user_role(self):
        selected = self.user_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a user whose role you want to change!"
            )
            return

        values = self.user_tree.item(selected[0], "values")

        user_id = values[0]
        full_name = values[1]
        current_role = values[4]

        if current_role == "admin":
            new_role = "user"
        else:
            new_role = "admin"

        confirm = messagebox.askyesno(
            "Confirmation",
            f"Bạn có muốn thay đổi quyền của tài khoản:\n"
            f"{full_name}\n"
            f"from {current_role} to {new_role}?"
        )

        if not confirm:
            return

        conn = None
        cursor = None

        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                UPDATE users
                SET role = ?
                WHERE id = ?
            """, (new_role, user_id))

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Account role changed!"
            )

            self.show_all_users_gui()

        except Exception as e:
            if conn:
                conn.rollback()

            messagebox.showerror(
                "Error",
                f"Không thể thay đổi quyền:\n{e}"
            )

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()


    def add_user_gui(self):
        if self.current_user["role"] != "admin":
            messagebox.showerror("Error", "You do not have permission!")
            return

        window = tk.Toplevel(self.root)
        window.title("ADD USER")
        window.geometry("460x570")
        window.resizable(False, False)
        window.configure(bg=BG_COLOR)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="CREATE NEW ACCOUNT",
            font=("Arial", 19, "bold"),
            bg=BG_COLOR,
            fg=PRIMARY_COLOR
        ).pack(pady=20)

        form = tk.Frame(window, bg=BG_COLOR)
        form.pack(fill="x", padx=35)

        def create_field(label):
            tk.Label(
                form,
                text=label,
                font=("Arial", 11, "bold"),
                bg=BG_COLOR
            ).pack(anchor="w", pady=(10, 4))

            entry = tk.Entry(
                form,
                font=("Arial", 12)
            )
            entry.pack(fill="x", ipady=6)
            return entry

        name_entry = create_field("Full name:")
        email_entry = create_field("Email:")
        phone_entry = create_field("Phone number:")
        password_entry = create_field("Password:")
        password_entry.configure(show="*")

        tk.Label(
            form,
            text="Role:",
            font=("Arial", 11, "bold"),
            bg=BG_COLOR
        ).pack(anchor="w", pady=(10, 4))

        role_combo = ttk.Combobox(
            form,
            values=["user", "admin"],
            state="readonly",
            font=("Arial", 11)
        )
        role_combo.pack(fill="x", ipady=5)
        role_combo.set("user")

        def save_user():
            full_name = name_entry.get().strip()
            email = email_entry.get().strip()
            phone = phone_entry.get().strip()
            password = password_entry.get()
            role = role_combo.get()

            if not full_name or not email or not password:
                messagebox.showwarning(
                    "Missing information",
                    "Please enter your full name, email, and password!",
                    parent=window
                )
                return

            if len(password) < 6:
                messagebox.showwarning(
                    "Invalid password",
                    "The password must contain at least 6 characters!",
                    parent=window
                )
                return

            if "@" not in email or "." not in email:
                messagebox.showwarning(
                    "Invalid email",
                    "Please enter a valid email address!",
                    parent=window
                )
                return

            conn = None
            cursor = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Could not connect to the database!")

                cursor = conn.cursor()

                cursor.execute(
                    "SELECT id FROM users WHERE email = ?",
                    (email,)
                )

                if cursor.fetchone():
                    messagebox.showwarning(
                        "Email already exists",
                        "This email is already registered!",
                        parent=window
                    )
                    return

                password_hash = hash_password(password)

                cursor.execute("""
                    INSERT INTO users
                        (full_name, email, password_hash, phone, role)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    full_name,
                    email,
                    password_hash,
                    phone or None,
                    role
                ))

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "New account created successfully!",
                    parent=window
                )

                window.destroy()
                self.show_all_users_gui()

            except Exception as error:
                if conn:
                    conn.rollback()

                messagebox.showerror(
                    "Account creation error",
                    str(error),
                    parent=window
                )

            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="✓ SAVE USER",
            font=("Arial", 12, "bold"),
            bg="#176B55",
            fg="white",
            cursor="hand2",
            command=save_user
        ).pack(fill="x", padx=35, pady=25, ipady=10)

        tk.Button(
            window,
            text="CLOSE",
            font=("Arial", 10),
            bg="#777777",
            fg="white",
            command=window.destroy
        ).pack(pady=5)

    
    def delete_user_gui(self):
        if self.current_user["role"] != "admin":
            messagebox.showerror("Error", "You do not have permission!")
            return

        selected = self.user_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a user to delete!"
            )
            return

        values = self.user_tree.item(
            selected[0], "values"
        )

        user_id = int(values[0])
        full_name = values[1]
        email = values[2]
        role = values[4]

        # Do not allow an administrator to delete the currently logged-in account
        if user_id == self.current_user["id"]:
            messagebox.showwarning(
                "Unable to delete",
                "You cannot delete the account currently logged in!"
            )
            return

        confirm = messagebox.askyesno(
            "Confirm user deletion",
            f"Bạn có chắc chắn muốn xóa tài khoản này?\n\n"
            f"Full name: {full_name}\n"
            f"Email: {email}\n"
            f"Role: {role}\n\n"
            "This action cannot be undone!"
        )

        if not confirm:
            return

        conn = None
        cursor = None

        try:
            conn = get_connection()

            if conn is None:
                raise Exception("Could not connect to the database!")

            cursor = conn.cursor()

            # Do not allow deletion of the last administrator
            if role == "admin":
                cursor.execute("""
                    SELECT COUNT(*)
                    FROM users
                    WHERE role = 'admin'
                """)

                admin_count = cursor.fetchone()[0]

                if admin_count <= 1:
                    raise Exception(
                        "The last administrator cannot be deleted!"
                    )

            # Check related records
            cursor.execute("""
                SELECT
                    (SELECT COUNT(*) FROM bookings
                    WHERE user_id = ?),
                    (SELECT COUNT(*) FROM reviews
                    WHERE user_id = ?)
            """, (user_id, user_id))

            booking_count, review_count = cursor.fetchone()

            if booking_count > 0 or review_count > 0:
                raise Exception(
                    "Unable to delete this account because it has "
                    "lịch sử đặt sân hoặc đánh giá.\n\n"
                    f"Number of bookings: {booking_count}\n"
                    f"Number of reviews: {review_count}\n\n"
                    "To preserve system history, "
                    "this account will be retained."
                )

            cursor.execute("""
                DELETE FROM users
                WHERE id = ?
            """, (user_id,))

            if cursor.rowcount == 0:
                raise Exception("User not found!")

            conn.commit()

            messagebox.showinfo(
                "Success",
                f"Deleted account {full_name}!"
            )

            self.show_all_users_gui()

        except Exception as error:
            if conn:
                conn.rollback()

            messagebox.showerror(
                "Delete user error",
                str(error)
            )

        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()



    def update_user_info(self):
        selected = self.user_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select an account to update!"
            )
            return

        values = self.user_tree.item(
            selected[0],
            "values"
        )

        user_id = values[0]
        current_name = values[1]
        current_email = values[2]
        current_phone = values[3]

        # Create update window
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Update user information")
        edit_window.geometry("500x430")
        edit_window.configure(bg=BG_COLOR)
        edit_window.resizable(False, False)
        edit_window.transient(self.root)
        edit_window.grab_set()

        tk.Label(
            edit_window,
            text="UPDATE INFORMATION",
            font=("Arial", 18, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=20)

        form_frame = tk.Frame(
            edit_window,
            bg=BG_COLOR
        )
        form_frame.pack(fill="both", padx=40, pady=10)

        # Full name
        tk.Label(
            form_frame,
            text="Full name:",
            font=("Arial", 11, "bold"),
            bg=BG_COLOR
        ).pack(anchor="w", pady=(5, 3))

        name_entry = tk.Entry(
            form_frame,
            font=("Arial", 12),
            width=40
        )
        name_entry.pack(fill="x", ipady=6)
        name_entry.insert(0, current_name)

        # Email
        tk.Label(
            form_frame,
            text="Email address:",
            font=("Arial", 11, "bold"),
            bg=BG_COLOR
        ).pack(anchor="w", pady=(15, 3))

        email_entry = tk.Entry(
            form_frame,
            font=("Arial", 12),
            width=40
        )
        email_entry.pack(fill="x", ipady=6)
        email_entry.insert(0, current_email)

        # Phone number
        tk.Label(
            form_frame,
            text="Phone number:",
            font=("Arial", 11, "bold"),
            bg=BG_COLOR
        ).pack(anchor="w", pady=(15, 3))

        phone_entry = tk.Entry(
            form_frame,
            font=("Arial", 12),
            width=40
        )
        phone_entry.pack(fill="x", ipady=6)
        phone_entry.insert(0, current_phone or "")

        def save_user_info():
            full_name = name_entry.get().strip()
            email = email_entry.get().strip()
            phone = phone_entry.get().strip()

            if not full_name or not email:
                messagebox.showwarning(
                    "Notice",
                    "Full name and email cannot be empty!",
                    parent=edit_window
                )
                return

            if "@" not in email or "." not in email.split("@")[-1]:
                messagebox.showwarning(
                    "Notice",
                    "Invalid email address!",
                    parent=edit_window
                )
                return

            if phone and not phone.isdigit():
                messagebox.showwarning(
                    "Notice",
                    "The phone number may contain digits only!",
                    parent=edit_window
                )
                return

            if phone and len(phone) < 9:
                messagebox.showwarning(
                    "Notice",
                    "The phone number must contain at least 9 digits!",
                    parent=edit_window
                )
                return

            conn = None
            cursor = None

            try:
                conn = get_connection()
                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE users
                    SET full_name = ?,
                        email = ?,
                        phone = ?
                    WHERE id = ?
                """, (
                    full_name,
                    email,
                    phone or None,
                    user_id
                ))

                conn.commit()

                # Update the current session information if editing your own account
                if str(self.current_user["id"]) == str(user_id):
                    self.current_user["full_name"] = full_name
                    self.current_user["email"] = email

                messagebox.showinfo(
                    "Success",
                    "User information updated successfully!",
                    parent=edit_window
                )

                edit_window.destroy()
                self.show_all_users_gui()

            except Exception as e:
                if conn:
                    conn.rollback()

                messagebox.showerror(
                    "Error",
                    f"Không thể cập nhật thông tin:\n{e}",
                    parent=edit_window
                )

            finally:
                if cursor:
                    cursor.close()
                if conn:
                    conn.close()

        button_frame = tk.Frame(
            edit_window,
            bg=BG_COLOR
        )
        button_frame.pack(pady=25)

        tk.Button(
            button_frame,
            text="SAVE CHANGES",
            font=("Arial", 11, "bold"),
            bg="#287A55",
            fg="white",
            command=save_user_info
        ).pack(side="left", padx=10, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="CANCEL",
            font=("Arial", 11, "bold"),
            bg="#B84040",
            fg="white",
            command=edit_window.destroy
        ).pack(side="left", padx=10, ipadx=25, ipady=8)

        name_entry.focus_set()

    # ==============================
    # COURT MANAGEMENT
    # ==============================

    def show_manage_courts(self):
        self.clear_content()

        tk.Label(
            self.content_frame,
            text="COURT MANAGEMENT",
            font=("Arial", 20, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=15)

        columns = ("id", "court_name", "facility", "price", "status")

        self.court_tree = ttk.Treeview(
            self.content_frame,
            columns=columns,
            show="headings",
            height=12
        )

        headings = {
            "id": "Court ID",
            "court_name": "Court name",
            "facility": "Facility",
            "price": "Hourly rate",
            "status": "Status"
        }

        widths = {
            "id": 70,
            "court_name": 180,
            "facility": 200,
            "price": 130,
            "status": 130
        }

        for column in columns:
            self.court_tree.heading(column, text=headings[column])
            self.court_tree.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.court_tree.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.load_courts_admin()

        button_frame = tk.Frame(self.content_frame, bg=BG_COLOR)
        button_frame.pack(pady=15)

        tk.Button(
            button_frame,
            text="ADD COURT",
            bg="#176B52",
            fg="white",
            command=self.show_add_court
        ).pack(side="left", padx=5, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="EDIT COURT",
            bg="#2878B5",
            fg="white",
            command=self.show_edit_court
        ).pack(side="left", padx=5, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="DELETE COURT",
            bg="#C74747",
            fg="white",
            command=self.delete_court
        ).pack(side="left", padx=5, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="REFRESH",
            bg="#777777",
            fg="white",
            command=self.load_courts_admin
        ).pack(side="left", padx=5, ipadx=15, ipady=8)

        tk.Button(
            button_frame,
            text="BACK",
            bg="#555555",
            fg="white",
            command=self.show_admin_dashboard
        ).pack(side="left", padx=5, ipadx=15, ipady=8)

    # ==============================
    # DISPLAY COURT LIST
    # ==============================

    def load_courts_admin(self):
        if not hasattr(self, "court_tree"):
            return

        for item in self.court_tree.get_children():
            self.court_tree.delete(item)

        conn = get_connection()

        if conn is None:
            messagebox.showerror(
                "Error",
                "Unable to connect to the database!"
            )
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    c.id,
                    c.court_name,
                    f.name,
                    c.price_per_hour,
                    c.status
                FROM courts c
                INNER JOIN facilities f
                    ON c.facility_id = f.id
                ORDER BY c.id
            """)

            for row in cursor.fetchall():
                status = (
                    "Active"
                    if row[4] == "available"
                    else "Maintenance"
                )

                self.court_tree.insert(
                    "",
                    "end",
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        f"{row[3]:,.0f} VND",
                        status
                    )
                )

        except Exception as e:
            messagebox.showerror("Error", str(e))

        finally:
            conn.close()

    def show_add_court(self):
        import tkinter as tk
        from tkinter import ttk, messagebox

        window = tk.Toplevel(self.root)
        window.title("ADD BADMINTON COURT")
        window.geometry("450x390")
        window.configure(bg=BG_COLOR)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="ADD BADMINTON COURT",
            font=("Arial", 17, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=20)

        form = tk.Frame(window, bg=BG_COLOR)
        form.pack(fill="x", padx=35)

        tk.Label(
            form, text="Court name:",
            bg=BG_COLOR, font=("Arial", 11)
        ).pack(anchor="w")

        name_entry = tk.Entry(form, font=("Arial", 11))
        name_entry.pack(fill="x", pady=(5, 15))

        tk.Label(
            form, text="Facility:",
            bg=BG_COLOR, font=("Arial", 11)
        ).pack(anchor="w")

        facility_combo = ttk.Combobox(
            form,
            font=("Arial", 11),
            state="readonly"
        )
        facility_combo.pack(fill="x", pady=(5, 15))

        tk.Label(
            form, text="Hourly rental rate (VND):",
            bg=BG_COLOR, font=("Arial", 11)
        ).pack(anchor="w")

        price_entry = tk.Entry(form, font=("Arial", 11))
        price_entry.pack(fill="x", pady=(5, 15))

        # Load the facility list from SQL Server
        conn = None

        try:
            conn = get_connection()

            if conn is None:
                raise Exception("Unable to connect to the database!")

            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name
                FROM facilities
                ORDER BY id
            """)

            facilities = cursor.fetchall()

            if not facilities:
                messagebox.showwarning(
                    "Notice",
                    "No badminton facilities are available!",
                    parent=window
                )
                window.destroy()
                return

            facility_map = {
                str(row[1]): row[0]
                for row in facilities
            }

            facility_combo["values"] = list(facility_map.keys())
            facility_combo.current(0)

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Không thể tải danh sách cơ sở:\n{e}",
                parent=window
            )
            window.destroy()
            return

        finally:
            if conn:
                conn.close()

        def save_court():
            court_name = name_entry.get().strip()
            facility_name = facility_combo.get().strip()
            price_text = price_entry.get().strip()

            if not court_name or not facility_name or not price_text:
                messagebox.showwarning(
                    "Missing information",
                    "Please fill in all required fields!",
                    parent=window
                )
                return

            try:
                price = int(
                    price_text.replace(",", "").replace(".", "")
                )

                if price <= 0:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Error",
                    "The rental rate must be a positive integer!",
                    parent=window
                )
                return

            facility_id = facility_map[facility_name]

            conn = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Unable to connect to the database!")

                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO courts
                        (court_name, facility_id, price_per_hour, status)
                    VALUES (?, ?, ?, ?)
                """, (
                    court_name,
                    facility_id,
                    price,
                    "available"
                ))

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "Badminton court added successfully!",
                    parent=window
                )

                window.destroy()
                self.load_courts_admin()

            except Exception as e:
                if conn:
                    conn.rollback()

                messagebox.showerror(
                    "Add court error",
                    str(e),
                    parent=window
                )

            finally:
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="SAVE COURT",
            bg=PRIMARY_COLOR,
            fg="white",
            font=("Arial", 11, "bold"),
            command=save_court,
            cursor="hand2",
            relief="flat"
        ).pack(fill="x", padx=35, pady=20, ipady=8)

        name_entry.focus_set()

    def show_edit_court(self):
        import tkinter as tk
        from tkinter import ttk, messagebox

        selected = self.court_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a court to edit!"
            )
            return

        values = self.court_tree.item(selected[0], "values")

        court_id = values[0]
        old_name = values[1]
        old_facility = values[2]
        old_price = str(values[3]).replace(" VND", "").replace(",", "").replace(".", "")
        old_status = values[4]

        window = tk.Toplevel(self.root)
        window.title("EDIT COURT DETAILS")
        window.geometry("450x440")
        window.configure(bg=BG_COLOR)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="UPDATE COURT DETAILS",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR,
            fg=DARK_COLOR
        ).pack(pady=20)

        form = tk.Frame(window, bg=BG_COLOR)
        form.pack(fill="x", padx=35)

        tk.Label(
            form, text="Court name:",
            bg=BG_COLOR
        ).pack(anchor="w")

        name_entry = tk.Entry(form, font=("Arial", 11))
        name_entry.insert(0, old_name)
        name_entry.pack(fill="x", pady=(5, 15))

        tk.Label(
            form, text="Facility:",
            bg=BG_COLOR
        ).pack(anchor="w")

        facility_combo = ttk.Combobox(
            form,
            font=("Arial", 11),
            state="readonly"
        )
        facility_combo.pack(fill="x", pady=(5, 15))

        tk.Label(
            form, text="Hourly rental rate (VND):",
            bg=BG_COLOR
        ).pack(anchor="w")

        price_entry = tk.Entry(form, font=("Arial", 11))
        price_entry.insert(0, old_price)
        price_entry.pack(fill="x", pady=(5, 15))

        tk.Label(
            form, text="Status:",
            bg=BG_COLOR
        ).pack(anchor="w")

        status_combo = ttk.Combobox(
            form,
            font=("Arial", 11),
            state="readonly",
            values=["available", "maintenance"]
        )
        status_combo.pack(fill="x", pady=(5, 15))

        # Convert the displayed status to the database value
        status_combo.set(
            "available"
            if old_status == "Active"
            else "maintenance"
        )

        # Get facility list
        conn = None

        try:
            conn = get_connection()

            if conn is None:
                raise Exception("Unable to connect to the database!")

            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name
                FROM facilities
                ORDER BY id
            """)

            facilities = cursor.fetchall()

            facility_map = {
                str(row[1]): row[0]
                for row in facilities
            }

            facility_combo["values"] = list(facility_map.keys())

            if old_facility in facility_map:
                facility_combo.set(old_facility)
            elif facilities:
                facility_combo.current(0)

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Không thể tải danh sách cơ sở:\n{e}",
                parent=window
            )
            window.destroy()
            return

        finally:
            if conn:
                conn.close()

        def save_changes():
            court_name = name_entry.get().strip()
            facility_name = facility_combo.get().strip()
            price_text = price_entry.get().strip()
            status = status_combo.get()

            if not court_name or not facility_name or not price_text:
                messagebox.showwarning(
                    "Notice",
                    "Please fill in all required fields!",
                    parent=window
                )
                return

            try:
                price = int(
                    price_text.replace(",", "").replace(".", "")
                )

                if price <= 0:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Error",
                    "The rental rate must be a positive integer!",
                    parent=window
                )
                return

            facility_id = facility_map[facility_name]

            conn = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Unable to connect to the database!")

                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE courts
                    SET court_name = ?,
                        facility_id = ?,
                        price_per_hour = ?,
                        status = ?
                    WHERE id = ?
                """, (
                    court_name,
                    facility_id,
                    price,
                    status,
                    court_id
                ))

                if cursor.rowcount == 0:
                    raise Exception("The court to update could not be found!")

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "Court updated successfully!",
                    parent=window
                )

                window.destroy()
                self.load_courts_admin()

            except Exception as e:
                if conn:
                    conn.rollback()

                messagebox.showerror(
                    "Update error",
                    str(e),
                    parent=window
                )

            finally:
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="SAVE CHANGES",
            bg=PRIMARY_COLOR,
            fg="white",
            font=("Arial", 11, "bold"),
            command=save_changes,
            cursor="hand2",
            relief="flat"
        ).pack(fill="x", padx=35, pady=15, ipady=8)


    def show_add_court(self):
        window = tk.Toplevel(self.root)
        window.title("Add badminton court")
        window.geometry("420x380")
        window.configure(bg=BG_COLOR)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="ADD NEW COURT",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR
        ).pack(pady=15)

        tk.Label(
            window,
            text="Facility name:",
            bg=BG_COLOR
        ).pack()

        facility_combo = ttk.Combobox(
            window,
            state="readonly",
            width=38
        )
        facility_combo.pack(pady=5)

        tk.Label(
            window,
            text="Court name:",
            bg=BG_COLOR
        ).pack()

        name_entry = tk.Entry(window, width=42)
        name_entry.pack(pady=5)

        tk.Label(
            window,
            text="Hourly rental rate (VND):",
            bg=BG_COLOR
        ).pack()

        price_entry = tk.Entry(window, width=42)
        price_entry.pack(pady=5)

        # Get facilities and map names to IDs
        facility_map = {}
        conn = None

        try:
            conn = get_connection()

            if conn is None:
                raise Exception("Unable to connect to the database!")

            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name
                FROM dbo.facilities
                ORDER BY id
            """)

            facilities = cursor.fetchall()

            facility_map = {
                str(row[1]): int(row[0])
                for row in facilities
            }

            if not facility_map:
                messagebox.showwarning(
                    "Notice",
                    "There are no facilities yet. Please add a facility first!",
                    parent=window
                )
                window.destroy()
                return

            facility_combo["values"] = list(facility_map.keys())
            facility_combo.current(0)

        except Exception as e:
            messagebox.showerror("Error", str(e), parent=window)
            window.destroy()
            return

        finally:
            if conn:
                conn.close()

        def save_court():
            court_name = name_entry.get().strip()
            facility_name = facility_combo.get().strip()
            price_text = price_entry.get().strip()

            if not court_name or not facility_name or not price_text:
                messagebox.showwarning(
                    "Missing information",
                    "Please fill in all required fields!",
                    parent=window
                )
                return

            # Get the ID from the facility name; never use int(facility_name)
            facility_id = facility_map.get(facility_name)

            if facility_id is None:
                messagebox.showerror(
                    "Error",
                    "The selected facility is invalid!",
                    parent=window
                )
                return

            try:
                price = float(
                    price_text.replace(",", "").replace(".", "").replace(" ", "")
                )

                if price <= 0:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Invalid data",
                    "The rental rate must be a number greater than 0!",
                    parent=window
                )
                return

            conn = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Unable to connect to the database!")

                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO dbo.courts
                        (facility_id, court_name, price_per_hour, status)
                    VALUES (?, ?, ?, ?)
                """, (
                    facility_id,
                    court_name,
                    price,
                    "available"
                ))

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "New court added!",
                    parent=window
                )

                window.destroy()
                self.load_courts_admin()

            except Exception as e:
                if conn:
                    conn.rollback()

                messagebox.showerror(
                    "Add court error",
                    str(e),
                    parent=window
                )

            finally:
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="SAVE COURT",
            bg=PRIMARY_COLOR,
            fg="white",
            command=save_court
        ).pack(pady=20, ipadx=25, ipady=8)

    def show_edit_court(self):
        selected = self.court_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a court to edit!"
            )
            return

        values = self.court_tree.item(selected[0], "values")

        court_id = int(values[0])
        old_name = values[1]
        old_facility = values[2]
        old_price = (
            str(values[3])
            .replace(" VND", "")
            .replace(",", "")
            .replace(".", "")
            .strip()
        )

        window = tk.Toplevel(self.root)
        window.title("Edit court information")
        window.geometry("420x430")
        window.configure(bg=BG_COLOR)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="UPDATE COURT",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR
        ).pack(pady=15)

        tk.Label(window, text="Court name:", bg=BG_COLOR).pack()

        name_entry = tk.Entry(window, width=42)
        name_entry.insert(0, old_name)
        name_entry.pack(pady=5)

        tk.Label(window, text="Facility:", bg=BG_COLOR).pack()

        facility_combo = ttk.Combobox(
            window,
            state="readonly",
            width=38
        )
        facility_combo.pack(pady=5)

        tk.Label(
            window,
            text="Hourly rental rate (VND):",
            bg=BG_COLOR
        ).pack()

        price_entry = tk.Entry(window, width=42)
        price_entry.insert(0, old_price)
        price_entry.pack(pady=5)

        facility_map = {}
        conn = None

        try:
            conn = get_connection()

            if conn is None:
                raise Exception("Unable to connect to the database!")

            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, name
                FROM dbo.facilities
                ORDER BY id
            """)

            facilities = cursor.fetchall()

            facility_map = {
                str(row[1]): int(row[0])
                for row in facilities
            }

            facility_combo["values"] = list(facility_map.keys())

            if old_facility in facility_map:
                facility_combo.set(old_facility)
            elif facilities:
                facility_combo.current(0)

        except Exception as e:
            messagebox.showerror("Error", str(e), parent=window)
            window.destroy()
            return

        finally:
            if conn:
                conn.close()

        def update_court():
            court_name = name_entry.get().strip()
            facility_name = facility_combo.get().strip()
            price_text = price_entry.get().strip()

            if not court_name or not facility_name or not price_text:
                messagebox.showwarning(
                    "Missing information",
                    "Please fill in all required fields!",
                    parent=window
                )
                return

            facility_id = facility_map.get(facility_name)

            if facility_id is None:
                messagebox.showerror(
                    "Error",
                    "The selected facility is invalid!",
                    parent=window
                )
                return

            try:
                price = float(
                    price_text.replace(",", "").replace(".", "").replace(" ", "")
                )

                if price <= 0:
                    raise ValueError

            except ValueError:
                messagebox.showerror(
                    "Invalid data",
                    "The rental rate must be a number greater than 0!",
                    parent=window
                )
                return

            conn = None

            try:
                conn = get_connection()

                if conn is None:
                    raise Exception("Unable to connect to the database!")

                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE dbo.courts
                    SET court_name = ?,
                        facility_id = ?,
                        price_per_hour = ?
                    WHERE id = ?
                """, (
                    court_name,
                    facility_id,
                    price,
                    court_id
                ))

                if cursor.rowcount == 0:
                    raise Exception("The court to edit could not be found!")

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "Court updated!"
                )

                window.destroy()
                self.load_courts_admin()

            except Exception as e:
                if conn:
                    conn.rollback()

                messagebox.showerror("Update error", str(e))

            finally:
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="UPDATE",
            bg=PRIMARY_COLOR,
            fg="white",
            command=update_court
        ).pack(pady=20, ipadx=25, ipady=8)


    # ==============================
    # ADD COURT
    # ==============================

    
    def show_add_court(self):
        window = tk.Toplevel(self.root)
        window.title("Add badminton court")
        window.geometry("420x390")
        window.configure(bg=BG_COLOR)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="ADD NEW COURT",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR
        ).pack(pady=15)

        # Select facility by name
        tk.Label(
            window,
            text="Facility:",
            bg=BG_COLOR
        ).pack()

        facility_combo = ttk.Combobox(
            window,
            state="readonly",
            width=35
        )
        facility_combo.pack(pady=5)

        # Court name
        tk.Label(
            window,
            text="Court name:",
            bg=BG_COLOR
        ).pack()

        name_entry = tk.Entry(window, width=38)
        name_entry.pack(pady=5)

        # Rental rate
        tk.Label(
            window,
            text="Hourly rental rate (VND):",
            bg=BG_COLOR
        ).pack()

        price_entry = tk.Entry(window, width=38)
        price_entry.pack(pady=5)

        # Save the mapping between facility names and IDs
        facility_map = {}

        conn = None

        try:
            conn = get_connection()

            if conn is None:
                raise Exception("Unable to connect to the database!")

            cursor = conn.cursor()

            cursor.execute("""
                SELECT id, name
                FROM dbo.facilities
                ORDER BY id
            """)

            facilities = cursor.fetchall()

            if not facilities:
                messagebox.showwarning(
                    "Notice",
                    "There are no facilities yet. Please add a facility first.",
                    parent=window
                )
                window.destroy()
                return

            # Facility name -> facility ID
            facility_map = {
                str(row[1]): int(row[0])
                for row in facilities
            }

            facility_combo["values"] = list(facility_map.keys())
            facility_combo.current(0)

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"Không thể tải danh sách cơ sở:\n{e}",
                parent=window
            )
            window.destroy()
            return

        finally:
            if conn:
                conn.close()

        # Handle court creation
        def save_court():
            conn = None

            try:
                facility_name = facility_combo.get().strip()
                court_name = name_entry.get().strip()
                price_text = price_entry.get().strip()

                if not facility_name:
                    raise ValueError("Please select a facility!")

                if not court_name:
                    raise ValueError("Court name cannot be empty!")

                if not price_text:
                    raise ValueError("Please enter the rental rate!")

                # Convert facility name to ID using a dictionary
                facility_id = facility_map.get(facility_name)

                if facility_id is None:
                    raise ValueError("The selected facility is invalid!")

                try:
                    price = float(
                        price_text.replace(",", "")
                        .replace(".", "")
                        .replace(" ", "")
                    )
                except ValueError:
                    raise ValueError("The rental rate must be a valid number!")

                if price <= 0:
                    raise ValueError("The rental rate must be greater than 0!")

                conn = get_connection()

                if conn is None:
                    raise Exception("Unable to connect to the database!")

                cursor = conn.cursor()

                cursor.execute("""
                    INSERT INTO dbo.courts
                        (facility_id, court_name, price_per_hour, status)
                    VALUES (?, ?, ?, ?)
                """, (
                    facility_id,
                    court_name,
                    price,
                    "available"
                ))

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "New court added!",
                    parent=window
                )

                window.destroy()
                self.load_courts_admin()

            except ValueError as e:
                messagebox.showerror(
                    "Invalid data",
                    str(e),
                    parent=window
                )

            except Exception as e:
                if conn:
                    conn.rollback()

                messagebox.showerror(
                    "Error",
                    str(e),
                    parent=window
                )

            finally:
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="SAVE COURT",
            bg=PRIMARY_COLOR,
            fg="white",
            font=("Arial", 11, "bold"),
            command=save_court,
            cursor="hand2"
        ).pack(pady=20, ipadx=25, ipady=8)

    # ==============================
    # EDIT COURT
    # ==============================

    def show_edit_court(self):
        selected = self.court_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a court to edit!"
            )
            return

        values = self.court_tree.item(selected[0], "values")
        court_id = values[0]

        window = tk.Toplevel(self.root)
        window.title("Edit court information")
        window.geometry("400x300")
        window.configure(bg=BG_COLOR)

        tk.Label(
            window,
            text="UPDATE COURT",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR
        ).pack(pady=15)

        tk.Label(window, text="Court name:", bg=BG_COLOR).pack()

        name_entry = tk.Entry(window)
        name_entry.insert(0, values[1])
        name_entry.pack(pady=5)

        tk.Label(
            window,
            text="Hourly rental rate:",
            bg=BG_COLOR
        ).pack()

        price_entry = tk.Entry(window)
        price_entry.insert(
            0,
            values[3].replace(" VND", "").replace(",", "")
        )
        price_entry.pack(pady=5)

        def update_court():
            conn = None

            try:
                name = name_entry.get().strip()
                price = float(price_entry.get())

                if not name:
                    raise ValueError("Court name cannot be empty!")

                if price <= 0:
                    raise ValueError("The rental rate must be greater than 0!")

                conn = get_connection()

                if conn is None:
                    raise Exception("Unable to connect to the database!")

                cursor = conn.cursor()

                cursor.execute("""
                    UPDATE courts
                    SET court_name = ?, price_per_hour = ?
                    WHERE id = ?
                """, (name, price, court_id))

                conn.commit()

                messagebox.showinfo(
                    "Success",
                    "Court updated!"
                )

                window.destroy()
                self.load_courts_admin()

            except ValueError as e:
                messagebox.showerror("Invalid data", str(e))

            except Exception as e:
                if conn:
                    conn.rollback()
                messagebox.showerror("Error", str(e))

            finally:
                if conn:
                    conn.close()

        tk.Button(
            window,
            text="UPDATE",
            bg=PRIMARY_COLOR,
            fg="white",
            command=update_court
        ).pack(pady=20, ipadx=25, ipady=8)

    # ==============================
    # DELETE COURT
    # ==============================

    def delete_court(self):
        selected = self.court_tree.selection()

        if not selected:
            messagebox.showwarning(
                "Notice",
                "Please select a court to delete!"
            )
            return

        values = self.court_tree.item(selected[0], "values")
        court_id = values[0]

        confirm = messagebox.askyesno(
            "Confirmation",
            f"Are you sure you want to delete court {values[1]}?"
        )

        if not confirm:
            return

        conn = get_connection()

        if conn is None:
            messagebox.showerror(
                "Error",
                "Unable to connect to the database!"
            )
            return

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT COUNT(*)
                FROM bookings
                WHERE court_id = ?
            """, (court_id,))

            count = cursor.fetchone()[0]

            if count > 0:
                messagebox.showwarning(
                    "Unable to delete",
                    "This court has booking history. "
                    "It cannot be deleted in order to preserve the data!"
                )
                return

            cursor.execute(
                "DELETE FROM courts WHERE id = ?",
                (court_id,)
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Court deleted!"
            )

            self.load_courts_admin()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Error", str(e))

        finally:
            conn.close()


    # ==============================
    # BOOKING MANAGEMENT
    # ==============================

    
    def show_all_bookings_gui(self):
        if not self.current_user or self.current_user["role"] != "admin":
            messagebox.showerror("Error", "You do not have permission to access this!")
            return

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="BOOKING MANAGEMENT",
            font=("Arial", 21, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE
        ).pack(fill="x", ipady=20)

        content = tk.Frame(
            self.content_frame,
            bg=BG_COLOR,
            padx=20,
            pady=20
        )
        content.pack(fill="both", expand=True)

        columns = (
            "id", "customer", "court",
            "start", "end", "price", "status"
        )

        table = ttk.Treeview(
            content,
            columns=columns,
            show="headings",
            height=15
        )

        headings = {
            "id": "Booking ID",
            "customer": "Customer",
            "court": "Court name",
            "start": "Start",
            "end": "End",
            "price": "Total amount",
            "status": "Status"
        }

        for column, heading in headings.items():
            table.heading(column, text=heading)
            table.column(column, width=125, anchor="center")

        table.pack(fill="both", expand=True)

        connection = get_connection()

        if connection is None:
            messagebox.showerror("Error", "Could not connect to the database!")
            return

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    b.id,
                    u.full_name,
                    c.court_name,
                    b.start_time,
                    b.end_time,
                    b.total_price,
                    b.status
                FROM bookings b
                JOIN users u ON b.user_id = u.id
                JOIN courts c ON b.court_id = c.id
                ORDER BY b.start_time DESC
            """)

            for booking in cursor.fetchall():
                if booking[6] == "confirmed":
                    status = "Confirmed"
                elif booking[6] == "cancelled":
                    status = "Cancelled"
                elif booking[6] == "reported":
                    status = "Payment pending approval"
                else:
                    status = "Awaiting deposit"

                table.insert(
                    "",
                    "end",
                    values=(
                        booking[0],
                        booking[1],
                        booking[2],
                        booking[3].strftime("%d/%m/%Y %H:%M"),
                        booking[4].strftime("%d/%m/%Y %H:%M"),
                        f"{booking[5]:,.0f} VND",
                        status
                    )
                )

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            connection.close()

        tk.Button(
            content,
            text="BACK TO ADMIN",
            bg=PRIMARY_COLOR,
            fg=WHITE,
            command=self.show_admin_dashboard
        ).pack(pady=15, ipadx=20, ipady=8)


    # ==============================
    # UPDATE COURT STATUS
    # ==============================

    def show_update_court_gui(self):
        if not self.current_user or self.current_user["role"] != "admin":
            return

        self.clear_content()

        tk.Label(
            self.content_frame,
            text="UPDATE COURT STATUS",
            font=("Arial", 21, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE
        ).pack(fill="x", ipady=20)

        content = tk.Frame(
            self.content_frame,
            bg=WHITE,
            padx=40,
            pady=30
        )
        content.place(
            relx=0.5,
            rely=0.52,
            anchor="center",
            width=480
        )

        tk.Label(
            content,
            text="Court ID",
            font=("Arial", 11, "bold"),
            bg=WHITE
        ).pack(anchor="w", pady=(5, 5))

        court_id_entry = tk.Entry(
            content,
            font=("Arial", 12)
        )
        court_id_entry.pack(fill="x", ipady=8)

        tk.Label(
            content,
            text="New status",
            font=("Arial", 11, "bold"),
            bg=WHITE
        ).pack(anchor="w", pady=(15, 5))

        status_var = tk.StringVar(value="available")

        status_combo = ttk.Combobox(
            content,
            textvariable=status_var,
            values=["available", "maintenance"],
            state="readonly",
            font=("Arial", 11)
        )
        status_combo.pack(fill="x", ipady=5)

        def update_status():
            court_id = court_id_entry.get().strip()
            status = status_var.get()

            if not court_id.isdigit():
                messagebox.showwarning(
                    "Notice",
                    "Court ID must be a number!"
                )
                return

            if not messagebox.askyesno(
                "Confirmation",
                f"Change the status of court {court_id}?"
            ):
                return

            connection = get_connection()

            if connection is None:
                messagebox.showerror(
                    "Error",
                    "Could not connect to the database!"
                )
                return

            try:
                cursor = connection.cursor()

                cursor.execute("""
                    UPDATE courts
                    SET status = ?
                    WHERE id = ?
                """, (status, int(court_id)))

                if cursor.rowcount == 0:
                    connection.rollback()
                    messagebox.showwarning(
                        "Notice",
                        "Court not found!"
                    )
                else:
                    connection.commit()
                    messagebox.showinfo(
                        "Success",
                        "Court status updated successfully!"
                    )

                    court_id_entry.delete(0, tk.END)

            except Exception as error:
                connection.rollback()
                messagebox.showerror("Error", str(error))

            finally:
                connection.close()

        tk.Button(
            content,
            text="UPDATE",
            font=("Arial", 11, "bold"),
            bg=PRIMARY_COLOR,
            fg=WHITE,
            command=update_status
        ).pack(fill="x", pady=20, ipady=10)

        tk.Button(
            content,
            text="BACK TO ADMIN",
            font=("Arial", 10),
            bg=WHITE,
            fg=PRIMARY_COLOR,
            command=self.show_admin_dashboard
        ).pack(pady=5)

    # ==============================
    # LOG OUT
    # ==============================

    def logout(self):
        self.current_user = None
        messagebox.showinfo(
            "Notice",
            "You have logged out successfully!"
        )
        self.show_login()


# ==============================
# RUN THE APPLICATION
# ==============================

if __name__ == "__main__":
    root = tk.Tk()
    app = BadmintonApp(root)
    root.mainloop()
