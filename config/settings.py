import os

BASE_URL = os.getenv("BASE_URL", "http://localhost:8080/api/v3")


DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "10"))


DEFAULT_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json"
}
