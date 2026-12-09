import bcrypt
from database.connection import get_connection


# =====================================
# 1. PASSWORD HASHING
# =====================================
def hash_password(password):
    password_bytes = password.encode("utf-8")

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed.decode("utf-8")


# =====================================
# 2. PASSWORD VERIFICATION
# =====================================
def check_password(password, password_hash):
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


# =====================================
# 3. ACCOUNT REGISTRATION
# =====================================
def register(full_name, email, password, phone=None):

    if not full_name.strip():
        print("Full name cannot be empty!")
        return False

    if not email.strip():
        print("Email cannot be empty!")
        return False

    if len(password) < 6:
        print("Password must contain at least 6 characters!")
        return False

    connection = get_connection()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        # Check whether the email already exists
        cursor.execute(
            "SELECT id FROM users WHERE email = ?",
            (email.strip(),)
        )

        if cursor.fetchone():
            print("This email has already been registered!")
            return False

        # Hash the password
        password_hash = hash_password(password)

        # Create a new account
        cursor.execute("""
            INSERT INTO users
                (full_name, email, password_hash, phone)
            VALUES (?, ?, ?, ?)
        """, (
            full_name.strip(),
            email.strip(),
            password_hash,
            phone
        ))

        connection.commit()

        print("Account registered successfully!")
        return True

    except Exception as error:
        connection.rollback()
        print("Registration error:", error)
        return False

    finally:
        connection.close()


# =====================================
# 4. ACCOUNT LOGIN
# =====================================
def login(email, password):

    connection = get_connection()

    if connection is None:
        return None

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, full_name, email, password_hash, role
            FROM users
            WHERE email = ?
        """, (email.strip(),))

        user = cursor.fetchone()

        if user is None:
            print("Email address does not exist!")
            return None

        if not check_password(password, user[3]):
            print("Incorrect password!")
            return None

        print("Login successful!")

        return {
            "id": user[0],
            "full_name": user[1],
            "email": user[2],
            "role": user[4]
        }

    except Exception as error:
        print("Login error:", error)
        return None

    finally:
        connection.close()


# =====================================
# 5. LOGOUT
# =====================================
def logout():
    print("You have logged out successfully!")


import bcrypt


def check_password(password, hashed_password):
    try:
        if isinstance(hashed_password, str):
            hashed_password = hashed_password.encode("utf-8")

        return bcrypt.checkpw(
            password.encode("utf-8"),
            hashed_password
        )
    except Exception as e:
        print("Password verification error:", e)
        return False


import bcrypt


def update_password(email, new_password):
    from database.connection import get_connection

    connection = get_connection()

    if connection is None:
        raise Exception("Unable to connect to SQL Server.")

    try:
        cursor = connection.cursor()

        # Check whether the email account exists
        cursor.execute(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        )

        user = cursor.fetchone()

        if user is None:
            raise Exception("Email address does not exist in the system.")

        # Hash the new password
        hashed_password = bcrypt.hashpw(
            new_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        # Update the password
        cursor.execute("""
            UPDATE users
            SET password_hash = ?
            WHERE email = ?
        """, (hashed_password, email))

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()