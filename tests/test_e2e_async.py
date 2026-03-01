import pytest
import asyncio
from http import HTTPStatus
from utils import generate_valid_pet, generate_valid_user, generate_valid_order

pytestmark = pytest.mark.asyncio

class TestAsyncE2EPetLifecycle:
    """Асинхронный E2E тест: Жизненный цикл питомца"""
    
    async def test_pet_lifecycle_async(self, async_api):
        pet_data = generate_valid_pet(status="available")
        
        response = await async_api.post("/pet", json=pet_data)
        assert response.status_code == HTTPStatus.OK
        pet_id = response.json()["id"]
        
        response = await async_api.get(f"/pet/{pet_id}")
        assert response.status_code == HTTPStatus.OK
        assert response.json()["id"] == pet_id
        assert response.json()["status"] == "available"
        
        update_data = {
            "id": pet_id,
            "name": "Updated E2E Pet",
            "status": "sold"
        }
        response = await async_api.put("/pet", json=update_data)
        assert response.status_code == HTTPStatus.OK
        
        response = await async_api.get(f"/pet/{pet_id}")
        assert response.status_code == HTTPStatus.OK
        assert response.json()["name"] == "Updated E2E Pet"
        assert response.json()["status"] == "sold"
        
        response = await async_api.delete(f"/pet/{pet_id}")
        assert response.status_code == HTTPStatus.OK
        
        response = await async_api.get(f"/pet/{pet_id}")
        assert response.status_code == HTTPStatus.NOT_FOUND


class TestAsyncE2EConcurrent:
    """Асинхронный тест с конкурентными операциями"""
    
    async def create_pet_task(self, async_api, index):
        """Задача для создания питомца"""
        pet_data = generate_valid_pet(status="available", name=f"Concurrent Pet {index}")
        response = await async_api.post("/pet", json=pet_data)
        assert response.status_code == HTTPStatus.OK
        return response.json()["id"]
    
    async def get_pet_task(self, async_api, pet_id):
        """Задача для получения питомца"""
        response = await async_api.get(f"/pet/{pet_id}")
        assert response.status_code == HTTPStatus.OK
        return response.json()
    
    async def delete_pet_task(self, async_api, pet_id):
        """Задача для удаления питомца"""
        response = await async_api.delete(f"/pet/{pet_id}")
        assert response.status_code == HTTPStatus.OK
    
    async def test_concurrent_pet_operations(self, async_api):
        create_tasks = [self.create_pet_task(async_api, i) for i in range(5)]
        pet_ids = await asyncio.gather(*create_tasks)
        assert len(pet_ids) == 5
        
        get_tasks = [self.get_pet_task(async_api, pet_id) for pet_id in pet_ids]
        pets = await asyncio.gather(*get_tasks)
        assert len(pets) == 5
        
        delete_tasks = [self.delete_pet_task(async_api, pet_id) for pet_id in pet_ids]
        await asyncio.gather(*delete_tasks)
        
        for pet_id in pet_ids:
            response = await async_api.get(f"/pet/{pet_id}")
            assert response.status_code == HTTPStatus.NOT_FOUND


class TestAsyncE2EWithTaskGroup:
    """Асинхронный тест с использованием TaskGroup"""
    
    async def create_and_verify_pet(self, async_api, index):
        """Создание и проверка питомца"""
        pet_data = generate_valid_pet(status="available", name=f"TaskGroup Pet {index}")
        
        response = await async_api.post("/pet", json=pet_data)
        assert response.status_code == HTTPStatus.OK
        pet_id = response.json()["id"]
        
        response = await async_api.get(f"/pet/{pet_id}")
        assert response.status_code == HTTPStatus.OK
        
        response = await async_api.delete(f"/pet/{pet_id}")
        assert response.status_code == HTTPStatus.OK
        
        return True
    
    async def test_task_group_example(self, async_api):
        async with asyncio.TaskGroup() as tg:
            task1 = tg.create_task(self.create_and_verify_pet(async_api, 1))
            task2 = tg.create_task(self.create_and_verify_pet(async_api, 2))
            task3 = tg.create_task(self.create_and_verify_pet(async_api, 3))
        
        assert task1.result() is True
        assert task2.result() is True
        assert task3.result() is True