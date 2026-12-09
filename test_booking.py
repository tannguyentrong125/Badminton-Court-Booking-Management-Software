from datetime import datetime
from bookings import (
    create_booking,
    show_user_bookings,
    cancel_booking
)


print("========== BADMINTON BOOKING ==========")

try:
    user_id = int(input("Enter User ID: "))
    court_id = int(input("Enter the Court ID you want to book: "))

    print("\nDate and time format: DD/MM/YYYY HH:MM")

    start_text = input("Start Time: ")
    end_text = input("End Time: ")

    start_time = datetime.strptime(
        start_text, "%d/%m/%Y %H:%M"
    )

    end_time = datetime.strptime(
        end_text, "%d/%m/%Y %H:%M"
    )

    booking_id = create_booking(
        user_id,
        court_id,
        start_time,
        end_time
    )

    if booking_id:
        print("\nBOOKING SUCCESSFUL!")

    print("\n========== BOOKING HISTORY ==========")

    show_user_bookings(user_id)

    # Cancel the booking if desired
    choice = input("\nWould you like to cancel the booking you just made? (y/n): ")

    if choice.lower() == "y" and booking_id:
        cancel_booking(booking_id, user_id)

except ValueError:
    print("Invalid input data!")

except Exception as error:
    print("An error occurred:", error)