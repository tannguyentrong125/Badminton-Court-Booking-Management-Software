from datetime import datetime
from admin import admin_menu

from auth import register, login, logout
from courts import (
    show_facilities,
    show_courts,
    search_court
)
from bookings import (
    create_booking,
    show_user_bookings,
    cancel_booking
)


# ==========================================
# SAFE INTEGER INPUT FUNCTION
# ==========================================
def input_int(message):
    while True:
        try:
            return int(input(message))
        except ValueError:
            print("Please enter a valid integer!")


# ==========================================
# 1. ACCOUNT REGISTRATION
# ==========================================
def register_menu():

    print("\n========== ACCOUNT REGISTRATION ==========")

    full_name = input("Full Name: ").strip()
    email = input("Email: ").strip()
    password = input("Password: ")
    phone = input("Phone Number: ").strip()

    register(
        full_name,
        email,
        password,
        phone if phone else None
    )


# ==========================================
# 2. COURT BOOKING
# ==========================================
def booking_menu(user):

    print("\n========== BADMINTON COURT BOOKING ==========")

    show_courts()

    court_id = input_int("\nEnter the court ID you want to book: ")

    print("\nDate and time format: DD/MM/YYYY HH:MM")

    try:
        start_text = input("Start Time: ")
        end_text = input("End Time: ")

        start_time = datetime.strptime(
            start_text, "%d/%m/%Y %H:%M"
        )

        end_time = datetime.strptime(
            end_text, "%d/%m/%Y %H:%M"
        )

        create_booking(
            user["id"],
            court_id,
            start_time,
            end_time
        )

    except ValueError:
        print("Invalid date or time!")


# ==========================================
# 3. COURT SEARCH
# ==========================================
def search_court_menu():

    print("\n========== SEARCH COURTS ==========")

    keyword = input("Enter court name: ").strip()

    if not keyword:
        print("Please enter a court name!")
        return

    results = search_court(keyword)

    if not results:
        print("No courts found!")
        return

    for court in results:
        print("--------------------------------")
        print("Court ID:", court[0])
        print("Court Name:", court[1])
        print("Facility:", court[2])
        print("Address:", court[3])
        print(f"Rental Price: {court[4]:,.0f} VND/hour")
        print("Status:", court[5])


# ==========================================
# 4. CANCEL A BOOKING
# ==========================================
def cancel_booking_menu(user):

    print("\n========== CANCEL BOOKING ==========")

    show_user_bookings(user["id"])

    booking_id = input_int(
        "\nEnter the booking ID you want to cancel: "
    )

    confirm = input(
        "Are you sure you want to cancel this booking? (y/n): "
    ).strip().lower()

    if confirm == "y":
        cancel_booking(
            booking_id,
            user["id"]
        )
    else:
        print("Cancellation operation skipped.")


# ==========================================
# 5. USER MENU
# ==========================================
def user_menu(user):

    while True:

        print("\n" + "=" * 45)
        print("       BADMINTON BOOKING SOFTWARE")
        print("=" * 45)

        print("Welcome:", user["full_name"])
        print("Email:", user["email"])

        print("\n1. View Facility List")
        print("2. View Court List")
        print("3. Search Courts")
        print("4. Book a Court")
        print("5. View Booking History")
        print("6. Cancel a Booking")
        print("0. Log Out")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            show_facilities()

        elif choice == "2":
            show_courts()

        elif choice == "3":
            search_court_menu()

        elif choice == "4":
            booking_menu(user)

        elif choice == "5":
            show_user_bookings(user["id"])

        elif choice == "6":
            cancel_booking_menu(user)

        elif choice == "0":
            logout()
            break

        else:
            print("Invalid option!")

        input("\nPress Enter to continue...")


# ==========================================
# 6. MAIN MENU
# ==========================================
def main():

    while True:

        print("\n" + "=" * 45)
        print("       BADMINTON BOOKING SOFTWARE")
        print("=" * 45)

        print("1. Create an Account")
        print("2. Log In")
        print("0. Exit the Program")

        choice = input("\nSelect an option: ").strip()

        if choice == "1":
            register_menu()

        elif choice == "2":

            print("\n========== LOGIN ==========")

            email = input("Email: ").strip()
            password = input("Password: ")

            user = login(email, password)

            if user:
                user_menu(user)

        elif choice == "0":
            print("Thank you for using our software!")
            break

        else:
            print("Please select a valid option!")


# ==========================================
# RUN THE PROGRAM
# ==========================================
if __name__ == "__main__":
    main()