import asyncio
from tools.auth import authenticate_user


async def test_auth():
    # Тестуємо логін з відомими даними
    test_cases = [
        ("user", "user"),
        ("admin", "admin"),
        ("egor", "egor"),
        ("artem_1", "wrong_password")  # неправильний пароль
    ]

    for username, password in test_cases:
        print(f"Testing: {username}/{password}")
        user = await authenticate_user(username, password)
        if user:
            print(f"✅ SUCCESS: {user.username}")
        else:
            print(f"❌ FAILED: {username}")
        print("---")


if __name__ == "__main__":
    asyncio.run(test_auth())