from database.connection import get_connection


def show_all_users():
    connection = get_connection()
    if connection is None:
        return

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT id, full_name, email, phone, role, created_at
            FROM users
            ORDER BY id DESC
        """)

        users = cursor.fetchall()

        print("\n========== USER LIST ==========")

        if not users:
            print("No users found!")
            return

        for user in users:
            print(
                f"ID: {user[0]} | "
                f"Full Name: {user[1]} | "
                f"Email: {user[2]} | "
                f"Phone: {user[3]} | "
                f"Role: {user[4]}"
            )

    except Exception as error:
        print("Error:", error)
    finally:
        connection.close()


def show_all_bookings():
    connection = get_connection()
    if connection is None:
        return

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                b.id,
                u.full_name,
                f.name,
                c.court_name,
                b.start_time,
                b.end_time,
                b.total_price,
                b.status
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            JOIN courts c ON b.court_id = c.id
            JOIN facilities f ON c.facility_id = f.id
            ORDER BY b.id DESC
        """)

        bookings = cursor.fetchall()

        print("\n========== BOOKING LIST ==========")

        if not bookings:
            print("No bookings found!")
            return

        for b in bookings:
            print("-" * 60)
            print(f"Booking ID: {b[0]}")
            print(f"Customer: {b[1]}")
            print(f"Facility: {b[2]}")
            print(f"Court: {b[3]}")
            print(f"Start Time: {b[4]}")
            print(f"End Time: {b[5]}")
            print(f"Total Price: {b[6]:,.0f} VND")
            print(f"Status: {b[7]}")

    except Exception as error:
        print("Error:", error)
    finally:
        connection.close()


def update_court_status_admin():
    court_id = input("Enter court ID: ").strip()
    status = input(
        "Enter status (available/maintenance): "
    ).strip().lower()

    if not court_id.isdigit():
        print("Invalid court ID!")
        return

    if status not in ("available", "maintenance"):
        print("Invalid status!")
        return

    connection = get_connection()
    if connection is None:
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE courts
            SET status = ?
            WHERE id = ?
        """, (status, int(court_id)))

        if cursor.rowcount == 0:
            print("Court not found!")
        else:
            connection.commit()
            print("Court status updated successfully!")

    except Exception as error:
        connection.rollback()
        print("Error:", error)
    finally:
        connection.close()


def admin_menu():
    while True:
        print("\n========== ADMIN DASHBOARD ==========")
        print("1. Manage Users")
        print("2. View All Bookings")
        print("3. Update Court Status")
        print("0. Go Back")

        choice = input("Select an option: ").strip()

        if choice == "1":
            show_all_users()
        elif choice == "2":
            show_all_bookings()
        elif choice == "3":
            update_court_status_admin()
        elif choice == "0":
            break
        else:
            print("Invalid selection!")