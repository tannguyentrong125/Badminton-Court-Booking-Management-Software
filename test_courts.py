from courts import (
    show_facilities,
    show_courts,
    search_court
)

print("========== FACILITY MANAGEMENT ==========")

show_facilities()

print("\n========== COURT MANAGEMENT ==========")

show_courts()

print("\n========== COURT SEARCH ==========")

keyword = input("Enter the court name to search for: ")

results = search_court(keyword)

if results:
    for court in results:
        print(
            f"Court ID: {court[0]} | "
            f"Court Name: {court[1]} | "
            f"Facility: {court[2]} | "
            f"Price: {court[4]:,.0f} VND/hour | "
            f"Status: {court[5]}"
        )
else:
    print("No courts found!")