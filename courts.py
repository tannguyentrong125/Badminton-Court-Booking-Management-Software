from database.connection import get_connection


# =====================================
# 1. GET FACILITY LIST
# =====================================
def get_facilities():

    connection = get_connection()

    if connection is None:
        return []

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, name, address, phone, description
            FROM facilities
            ORDER BY id
        """)

        facilities = cursor.fetchall()

        return facilities

    except Exception as error:
        print("Error retrieving facility list:", error)
        return []

    finally:
        connection.close()


# =====================================
# 2. DISPLAY FACILITY LIST
# =====================================
def show_facilities():

    facilities = get_facilities()

    print("\n========== FACILITY LIST ==========")

    if not facilities:
        print("No facilities available!")
        return

    for facility in facilities:
        print("--------------------------------")
        print("ID:", facility[0])
        print("Facility Name:", facility[1])
        print("Address:", facility[2])
        print("Phone:", facility[3])
        print("Description:", facility[4])


# =====================================
# 3. GET BADMINTON COURT LIST
# =====================================
def get_courts():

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
                c.status
            FROM courts c
            INNER JOIN facilities f
                ON c.facility_id = f.id
            ORDER BY c.id
        """)

        courts = cursor.fetchall()

        return courts

    except Exception as error:
        print("Error retrieving court list:", error)
        return []

    finally:
        connection.close()


# =====================================
# 4. DISPLAY COURT LIST
# =====================================
def show_courts():

    courts = get_courts()

    print("\n========== BADMINTON COURT LIST ==========")

    if not courts:
        print("No badminton courts available!")
        return

    for court in courts:
        print("--------------------------------")
        print("Court ID:", court[0])
        print("Court Name:", court[1])
        print("Facility:", court[2])
        print("Address:", court[3])
        print("Rental Price:", f"{court[4]:,.0f} VND/hour")
        print("Status:", court[5])


# =====================================
# 5. SEARCH COURTS BY NAME
# =====================================
def search_court(keyword):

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
                c.status
            FROM courts c
            INNER JOIN facilities f
                ON c.facility_id = f.id
            WHERE c.court_name LIKE ?
            ORDER BY c.id
        """, (f"%{keyword}%",))

        return cursor.fetchall()

    except Exception as error:
        print("Search error:", error)
        return []

    finally:
        connection.close()


# =====================================
# 6. ADD A BADMINTON COURT
# =====================================
def add_court(facility_id, court_name, price):

    if not court_name.strip():
        print("Court name cannot be empty!")
        return False

    if price < 0:
        print("Invalid court price!")
        return False

    connection = get_connection()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id FROM facilities
            WHERE id = ?
        """, (facility_id,))

        if cursor.fetchone() is None:
            print("Facility does not exist!")
            return False

        cursor.execute("""
            INSERT INTO courts
                (facility_id, court_name, price_per_hour)
            VALUES (?, ?, ?)
        """, (facility_id, court_name.strip(), price))

        connection.commit()

        print("Court added successfully!")
        return True

    except Exception as error:
        connection.rollback()
        print("Error adding court:", error)
        return False

    finally:
        connection.close()


# =====================================
# 7. UPDATE COURT STATUS
# =====================================
def update_court_status(court_id, status):

    if status not in ("available", "maintenance"):
        print("Invalid court status!")
        return False

    connection = get_connection()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE courts
            SET status = ?
            WHERE id = ?
        """, (status, court_id))

        if cursor.rowcount == 0:
            print("Court not found!")
            return False

        connection.commit()

        print("Court status updated successfully!")
        return True

    except Exception as error:
        connection.rollback()
        print("Update error:", error)
        return False

    finally:
        connection.close()