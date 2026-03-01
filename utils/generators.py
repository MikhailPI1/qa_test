import random
import string

from datetime import datetime

def generate_valid_user(**kwargs):
    """Генерация валидного пользователя"""
    user = {
        "id": random.randint(1, 999999),
        "username": ''.join(random.choices(string.ascii_lowercase, k=10)),
        "firstName": "John",
        "lastName": "Doe",
        "email": f"user{random.randint(1, 1000)}@test.com",
        "password": "password123",
        "phone": f"+7{random.randint(900, 999)}{random.randint(100, 999)}{random.randint(10, 99)}{random.randint(10, 99)}",
        "userStatus": 0
    }
    user.update(kwargs)
    return user


def generate_user_list(count=3, **common_kwargs):
    """Генерация списка пользователей"""
    return [generate_valid_user(**common_kwargs) for _ in range(count)]


def generate_valid_pet(**kwargs):
    """Генерация валидного питомца"""
    pet = {
        "id": random.randint(1, 999999),
        "name": ''.join(random.choices(string.ascii_letters, k=10)),
        "category": {
            "id": random.randint(1, 10),
            "name": ''.join(random.choices(string.ascii_letters, k=8))
        },
        "photoUrls": [
            f"https://example.com/photos/{random.randint(1, 1000)}.jpg"
        ],
        "tags": [
            {
                "id": random.randint(1, 5),
                "name": ''.join(random.choices(string.ascii_letters, k=6))
            }
        ],
        "status": random.choice(["available", "pending", "sold"])
    }
    pet.update(kwargs)
    return pet

def generate_valid_order(**kwargs):
    """Генерация валидного заказа"""
    order = {
        "id": random.randint(1, 999999),
        "petId": random.randint(1, 999999),
        "quantity": random.randint(1, 10),
        "shipDate": datetime.now().isoformat() + "Z",
        "status": random.choice(["placed", "approved", "delivered"]),
        "complete": random.choice([True, False])    }
    order.update(kwargs)
    return order