from auth import register, login

print("========== AUTHENTICATION TEST ==========")

# Register a test account
register(
    full_name="Nguyen Van A",
    email="test@example.com",
    password="123456",
    phone="0901234567"
)

print("\n========== LOGIN TEST ==========")

# Log in
user = login(
    email="test@example.com",
    password="123456"
)

if user:
    print("User Information:")
    print(user)