import secrets
import string
import time

reset_codes = {}


def generate_reset_code(email):
    chars = string.ascii_letters + string.digits
    code = ''.join(secrets.choice(chars) for _ in range(6))

    reset_codes[email.strip().lower()] = {
        "code": code,
        "created_at": time.time()
    }

    return code


def verify_reset_code(email, entered_code):
    email = email.strip().lower()

    if email not in reset_codes:
        return False, "Verification code not found!"

    data = reset_codes[email]

    if time.time() - data["created_at"] > 300:
        del reset_codes[email]
        return False, "Verification code has expired!"

    # Perform an exact comparison, distinguishing uppercase and lowercase letters
    if entered_code != data["code"]:
        # Invalidate the old code and generate a new one
        new_code = generate_reset_code(email)
        return False, f"Incorrect verification code!\nYour new code is: {new_code}"

    del reset_codes[email]
    return True, "Verification successful!"