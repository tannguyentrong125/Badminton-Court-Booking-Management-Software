
from datetime import datetime
from decimal import Decimal
from database.connection import get_connection
from tkinter import messagebox



# ==================================================
# 1. CHECK COURT AVAILABILITY FOR A TIME SLOT
# ==================================================
def check_court_available(court_id, start_time, end_time):

    if end_time <= start_time:
        print("The end time must be later than the start time!")
        return False

    connection = get_connection()
    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id
            FROM courts
            WHERE id = ? AND status = 'available'
        """, (court_id,))

        if cursor.fetchone() is None:
            print("The court does not exist or is under maintenance!")
            return False

        cursor.execute("""
            SELECT COUNT(*)
            FROM bookings
            WHERE court_id = ?
              AND status IN ('confirmed', 'pending_deposit')
              AND start_time < ?
              AND end_time > ?
        """, (court_id, end_time, start_time))

        if cursor.fetchone()[0] > 0:
            print("The court is already booked during this time slot!")
            return False

        return True

    except Exception as error:
        print("Court availability check error:", error)
        return False

    finally:
        connection.close()


# ==================================================
# 2. CALCULATE COURT RENTAL PRICE
# ==================================================
def calculate_price(court_id, start_time, end_time):

    if end_time <= start_time:
        raise ValueError("Invalid time range!")

    connection = get_connection()
    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT price_per_hour
            FROM courts
            WHERE id = ?
        """, (court_id,))

        result = cursor.fetchone()

        if result is None:
            print("Court not found!")
            return None

        price_per_hour = Decimal(str(result[0]))
        duration = Decimal(
            str((end_time - start_time).total_seconds())
        ) / Decimal("3600")

        return (price_per_hour * duration).quantize(
            Decimal("0.01")
        )

    except Exception as error:
        print("Price calculation error:", error)
        return None

    finally:
        connection.close()


# ==================================================
# 3. CREATE A COURT BOOKING
# deposit_amount defaults to 0: confirm directly
# deposit_amount greater than 0: wait for deposit confirmation
# ==================================================

from decimal import Decimal
from database.connection import get_connection


def create_booking(user_id, court_id, start_time, end_time):
    """
    Create a court booking:
    - Check whether the court has overlapping bookings.
    - Calculate the hourly rental fee.
    - Deposit amount = 50%.
    - Initial status: pending_deposit.
    """

    if end_time <= start_time:
        raise ValueError("The end time must be later than the start time.")

    connection = get_connection()

    if connection is None:
        raise Exception("Unable to connect to SQL Server.")

    try:
        cursor = connection.cursor()

        # Retrieve the court rental rate
        cursor.execute("""
            SELECT price_per_hour, status
            FROM courts
            WHERE id = ?
        """, (court_id,))

        court = cursor.fetchone()

        if court is None:
            raise Exception("Court not found.")

        if court[1] != "available":
            raise Exception("The court is under maintenance and cannot be booked.")

        # Check for overlapping bookings
        cursor.execute("""
            SELECT COUNT(*)
            FROM bookings
            WHERE court_id = ?
              AND status IN ('confirmed', 'pending_deposit')
              AND start_time < ?
              AND end_time > ?
        """, (court_id, end_time, start_time))

        if cursor.fetchone()[0] > 0:
            raise Exception("The court has already been booked during this time slot.")

        # Calculate the price
        price_per_hour = Decimal(str(court[0]))

        duration_seconds = Decimal(
            str((end_time - start_time).total_seconds())
        )

        hours = duration_seconds / Decimal("3600")

        total_price = (price_per_hour * hours).quantize(
            Decimal("1")
        )

        deposit_amount = (total_price * Decimal("0.5")).quantize(
            Decimal("1")
        )

        # Save the booking
        cursor.execute("""
            INSERT INTO bookings (
                user_id,
                court_id,
                start_time,
                end_time,
                total_price,
                status,
                deposit_amount,
                deposit_status
            )
            OUTPUT INSERTED.id
            VALUES (?, ?, ?, ?, ?, 'pending_deposit', ?, 'pending')
        """, (
            user_id,
            court_id,
            start_time,
            end_time,
            total_price,
            deposit_amount
        ))

        booking_id = cursor.fetchone()[0]

        connection.commit()

        return {
            "booking_id": booking_id,
            "total_price": total_price,
            "deposit_amount": deposit_amount,
            "hours": hours
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ==================================================
# 4. GET THE OVERALL STATUS OF EACH COURT
# Used by the Court Management screen
# ==================================================
def get_courts_with_status():

    connection = get_connection()
    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                c.id,
                c.court_name,
                f.name,
                f.address,
                c.price_per_hour,
                c.status,

                CASE
                    WHEN c.status = 'maintenance'
                        THEN N'Under Maintenance'

                    WHEN EXISTS (
                        SELECT 1
                        FROM bookings b
                        WHERE b.court_id = c.id
                          AND b.status = 'pending_deposit'
                          AND b.end_time > GETDATE()
                    )
                        THEN N'Awaiting Deposit'

                    WHEN EXISTS (
                        SELECT 1
                        FROM bookings b
                        WHERE b.court_id = c.id
                          AND b.status = 'confirmed'
                          AND b.end_time > GETDATE()
                    )
                        THEN N'Booked'

                    ELSE N'Available'
                END AS display_status

            FROM courts c
            INNER JOIN facilities f
                ON c.facility_id = f.id
            ORDER BY c.id
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Error retrieving court status:", error)
        return []

    finally:
        connection.close()


# ==================================================
# 5. USER BOOKING HISTORY
# Keep the original 7 columns to minimize impact on the existing interface
# ==================================================
def get_user_bookings(user_id):

    connection = get_connection()
    if connection is None:
        return []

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
                b.status
            FROM bookings b
            INNER JOIN courts c ON b.court_id = c.id
            INNER JOIN facilities f ON c.facility_id = f.id
            WHERE b.user_id = ?
            ORDER BY b.start_time DESC
        """, (user_id,))

        return cursor.fetchall()

    except Exception as error:
        print("Error retrieving booking history:", error)
        return []

    finally:
        connection.close()


# ==================================================
# 6. DISPLAY BOOKING HISTORY IN THE CONSOLE
# ==================================================
def show_user_bookings(user_id):

    bookings = get_user_bookings(user_id)

    print("\n========== BOOKING HISTORY ==========")

    if not bookings:
        print("You have no bookings yet!")
        return

    status_labels = {
        "confirmed": "Booked",
        "pending_deposit": "Awaiting Deposit",
        "cancelled": "Cancelled"
    }

    for booking in bookings:
        print("----------------------------------")
        print("Booking ID:", booking[0])
        print("Court Name:", booking[1])
        print("Facility:", booking[2])
        print("Start Time:", booking[3])
        print("End Time:", booking[4])
        print("Total Price:", f"{booking[5]:,.0f} VND")
        print(
            "Status:",
            status_labels.get(booking[6], booking[6])
        )


# ==================================================
# 7. CANCEL A BOOKING
# ==================================================
def cancel_booking(booking_id, user_id):

    connection = get_connection()
    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE bookings
            SET status = 'cancelled'
            WHERE id = ?
              AND user_id = ?
              AND status IN ('confirmed', 'pending_deposit')
              AND start_time > GETDATE()
        """, (booking_id, user_id))

        if cursor.rowcount == 0:
            connection.rollback()
            print("Unable to cancel the booking!")
            return False

        connection.commit()
        print("Booking cancelled successfully!")
        return True

    except Exception as error:
        connection.rollback()
        print("Booking cancellation error:", error)
        return False

    finally:
        connection.close()


# ==================================================
# 8. ADMIN CONFIRMS DEPOSIT RECEIPT
# ==================================================

def confirm_booking_deposit(booking_id):

    connection = get_connection()

    if connection is None:
        raise Exception("Unable to connect to SQL Server.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE bookings
            SET
                status = 'confirmed',
                deposit_status = 'paid'
            WHERE id = ?
              AND status = 'pending_deposit'
              AND deposit_status = 'reported'
              AND deposit_amount > 0
        """, (booking_id,))

        updated = cursor.rowcount

        if updated == 0:
            connection.rollback()
            return False

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Deposit confirmation error:", error)
        raise

    finally:
        connection.close()


def cancel_expired_bookings():
    """Automatically cancel unpaid bookings after 15 minutes."""
    connection = get_connection()

    if connection is None:
        return

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE bookings
            SET status = 'cancelled'
            WHERE status = 'pending_deposit'
              AND deposit_status = 'pending'
              AND created_at <= DATEADD(MINUTE, -15, GETDATE())
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def report_booking_payment(booking_id):
    connection = get_connection()

    if connection is None:
        raise Exception("Unable to connect to the database!")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE bookings
            SET deposit_status = 'reported'
            WHERE id = ?
              AND status = 'pending_deposit'
              AND deposit_status = 'pending'
              AND created_at > DATEADD(MINUTE, -15, GETDATE())
        """, (booking_id,))

        if cursor.rowcount == 0:
            raise Exception(
                "The booking is no longer awaiting payment."
            )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def get_pending_deposit_bookings():
    connection = get_connection()

    if connection is None:
        raise Exception("Unable to connect to SQL Server.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                b.id,
                u.full_name,
                u.phone,
                f.name,
                c.court_name,
                b.start_time,
                b.end_time,
                b.total_price,
                b.deposit_amount
            FROM bookings b
            INNER JOIN users u ON b.user_id = u.id
            INNER JOIN courts c ON b.court_id = c.id
            INNER JOIN facilities f ON c.facility_id = f.id
            WHERE b.status = 'pending_deposit'
              AND b.deposit_status = 'reported'
            ORDER BY b.created_at ASC
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Error retrieving bookings awaiting deposit confirmation:", error)
        raise

    finally:
        connection.close()



def cancel_expired_bookings():
    connection = get_connection()

    if connection is None:
        raise Exception("Unable to connect to SQL Server.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE bookings
            SET status = 'cancelled'
            WHERE status = 'pending_deposit'
              AND deposit_status = 'pending'
              AND created_at <= DATEADD(MINUTE, -15, GETDATE())
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
def report_deposit_payment(booking_id):
    """
    The customer reports that the bank transfer has been made.
    Receipt of the actual payment has not yet been confirmed.
    """

    connection = get_connection()

    if connection is None:
        raise Exception("Unable to connect to SQL Server.")

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE bookings
            SET deposit_status = 'reported'
            WHERE id = ?
              AND status = 'pending_deposit'
              AND deposit_status = 'pending'
              AND created_at > DATEADD(MINUTE, -15, GETDATE())
        """, (booking_id,))

        if cursor.rowcount == 0:
            raise Exception(
                "The booking does not exist, has expired, "
                "or payment has already been reported."
            )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()