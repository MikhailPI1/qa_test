import pytest
import requests
import aiohttp
import pytest_asyncio


from config.settings import BASE_URL, DEFAULT_TIMEOUT, DEFAULT_HEADERS
from utils import generate_valid_user, generate_valid_pet, generate_valid_order
from utils.logger import logger


class ApiClient:
    def __init__(self, base_address, timeout, headers):
        self.base_address = base_address
        self.timeout = timeout
        self.headers = headers

    def post(self, path="/", params=None, data=None, json=None):
        url = f"{self.base_address}{path}"
        logger.info(f"POST {url}")
        
        response = requests.post(url=url, params=params, data=data, json=json, headers=self.headers, timeout=self.timeout)
        
        logger.info(f"Response: {response.status_code}")
        return response

    def get(self, path="/", params=None, headers=None):
        url = f"{self.base_address}{path}"
        logger.info(f"GET {url}")
        
        response = requests.get(url=url, params=params, headers=self.headers, timeout=self.timeout)
        
        logger.info(f"Response: {response.status_code}")
        return response
    
    def put(self, path="/", params=None, data=None, json=None):
        url = f"{self.base_address}{path}"
        logger.info(f"PUT {url}")
        
        response = requests.put(url=url, params=params, data=data, json=json, headers=self.headers, timeout=self.timeout)
        
        logger.info(f"Response: {response.status_code}")
        return response
    
    def delete(self, path="/", params=None, data=None, json=None):
        url = f"{self.base_address}{path}"
        logger.info(f"DELETE {url}")
        
        response = requests.delete(url=url, params=params, data=data, json=json, headers=self.headers, timeout=self.timeout)
        
        logger.info(f"Response: {response.status_code}")
        return response
    

class AsyncResponse:
    """Обертка для совместимости с requests.Response"""
    def __init__(self, status, data):
        self.status_code = status
        self._data = data
    
    def json(self):
        return self._data
    
    def text(self):
        return str(self._data)


class AsyncApiClient:
    def __init__(self, base_address, timeout, headers):
        self.base_address = base_address
        self.timeout = timeout
        self.headers = headers
        self.session = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def _request(self, method, path, **kwargs):
        url = f"{self.base_address}{path}"
        logger.info(f"{method} {url}")
        
        async with self.session.request(
            method=method,
            url=url,
            headers=self.headers,
            timeout=self.timeout,
            **kwargs
        ) as response:
            logger.info(f"Response: {response.status}")
            
            try:
                response_data = await response.json()
            except:
                response_data = await response.text()
            
            return AsyncResponse(response.status, response_data)

    async def post(self, path="/", params=None, data=None, json=None):
        return await self._request("POST", path, params=params, data=data, json=json)

    async def get(self, path="/", params=None):
        return await self._request("GET", path, params=params)

    async def put(self, path="/", params=None, data=None, json=None):
        return await self._request("PUT", path, params=params, data=data, json=json)

    async def delete(self, path="/", params=None, data=None, json=None):
        return await self._request("DELETE", path, params=params, data=data, json=json)


@pytest.fixture(scope="session")
def api():
    return ApiClient(base_address=BASE_URL, timeout=DEFAULT_TIMEOUT, headers=DEFAULT_HEADERS)


@pytest.fixture(scope="module")
def create_user(api):
    created_users = []
    
    def _create_user(**kwargs):
        user_data = generate_valid_user(**kwargs)
        logger.info(f"Creating user: {user_data['username']}")
        response = api.post("/user", json=user_data)
        created_users.append(user_data)
        return user_data
    
    yield _create_user
    
    logger.info(f"Cleaning up {len(created_users)} users")
    for user in created_users:
        logger.info(f"Deleting user: {user['username']}")
        api.delete(f"/user/{user['username']}")


@pytest.fixture(scope="module")
def create_pet(api):
    created_pets = []
    
    def _create_pet(**kwargs):
        pet_data = generate_valid_pet(**kwargs)
        logger.info(f"Creating pet: {pet_data['id']}")
        response = api.post("/pet", json=pet_data)
        created_pets.append(pet_data["id"])
        return pet_data
    
    yield _create_pet
    
    logger.info(f"Cleaning up {len(created_pets)} pets")
    for pet_id in created_pets:
        logger.info(f"Deleting pet: {pet_id}")
        api.delete(f"/pet/{pet_id}")


@pytest.fixture(scope="module")
def create_order(api):
    created_orders = []
    
    def _create_order(**kwargs):
        order_data = generate_valid_order(**kwargs)
        logger.info(f"Creating order: {order_data['id']}")
        response = api.post("/store/order", json=order_data)
        created_orders.append(order_data["id"])
        return order_data
    
    yield _create_order
    
    logger.info(f"Cleaning up {len(created_orders)} orders")
    for order_id in created_orders:
        logger.info(f"Deleting order: {order_id}")
        api.delete(f"/store/order/{order_id}")

@pytest.fixture(autouse=True)
def log_test_name(request):
    """Логирование начала и конца теста"""
    logger.info(f"START {request.node.name}")
    yield
    logger.info(f"END {request.node.name}")

@pytest_asyncio.fixture
async def async_api():
    """Асинхронный API клиент"""
    async with AsyncApiClient(
        base_address=BASE_URL,
        timeout=DEFAULT_TIMEOUT,
        headers=DEFAULT_HEADERS
    ) as client:
        yield client


@pytest_asyncio.fixture
async def async_create_pet(async_api):
    """Асинхронная фикстура для создания питомца"""
    created_pets = []
    
    async def _create_pet(**kwargs):
        pet_data = generate_valid_pet(**kwargs)
        logger.info(f"Creating pet: {pet_data['id']}")
        response, data = await async_api.post("/pet", json=pet_data)
        created_pets.append(pet_data["id"])
        return data
    
    yield _create_pet
    
    for pet_id in created_pets:
        logger.info(f"Deleting pet: {pet_id}")
        await async_api.delete(f"/pet/{pet_id}")
