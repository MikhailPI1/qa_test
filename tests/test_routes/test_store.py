import pytest
import random
from http import HTTPStatus
from datetime import datetime, timedelta

from utils import generate_valid_order

class TestCreateOrder:
    
    @pytest.mark.parametrize("order_data_mod,expected_status", [
        ({"status": "placed"}, HTTPStatus.OK),
        ({"status": "approved"}, HTTPStatus.OK),
        ({"status": "delivered"}, HTTPStatus.OK),
        
        ({"quantity": 1}, HTTPStatus.OK),
        ({"quantity": 10}, HTTPStatus.OK),
        ({"quantity": 100}, HTTPStatus.OK),
        ({"quantity": 999999}, HTTPStatus.OK),
        
        ({"id": 1}, HTTPStatus.OK),
        ({"id": 999999999}, HTTPStatus.OK),
        
        ({"petId": 1}, HTTPStatus.OK),
        ({"petId": 999999999}, HTTPStatus.OK),
        
        ({"complete": True}, HTTPStatus.OK),
        ({"complete": False}, HTTPStatus.OK),
        
        ({"shipDate": "2024-01-01T00:00:00.000Z"}, HTTPStatus.OK),
        ({"shipDate": "2025-12-31T23:59:59.999Z"}, HTTPStatus.OK),
        
        ({"id": None}, HTTPStatus.BAD_REQUEST),
        ({"petId": None}, HTTPStatus.BAD_REQUEST),
        ({"quantity": None}, HTTPStatus.BAD_REQUEST),
        ({"shipDate": None}, HTTPStatus.BAD_REQUEST),
        ({"status": None}, HTTPStatus.BAD_REQUEST),
        ({"complete": None}, HTTPStatus.BAD_REQUEST),
        
        ({"id": "string"}, HTTPStatus.BAD_REQUEST),
        ({"id": []}, HTTPStatus.BAD_REQUEST),
        ({"id": {}}, HTTPStatus.BAD_REQUEST),
        ({"id": 1.5}, HTTPStatus.BAD_REQUEST),
        
        ({"petId": "string"}, HTTPStatus.BAD_REQUEST),
        ({"petId": []}, HTTPStatus.BAD_REQUEST),
        ({"petId": 1.5}, HTTPStatus.BAD_REQUEST),
        ({"petId": 0}, HTTPStatus.BAD_REQUEST),
        ({"petId": -1}, HTTPStatus.BAD_REQUEST),
        
        ({"quantity": "string"}, HTTPStatus.BAD_REQUEST),
        ({"quantity": []}, HTTPStatus.BAD_REQUEST),
        ({"quantity": 0}, HTTPStatus.BAD_REQUEST),
        ({"quantity": 1.5}, HTTPStatus.BAD_REQUEST),
        ({"quantity": -1}, HTTPStatus.BAD_REQUEST),
        
        ({"shipDate": 123}, HTTPStatus.BAD_REQUEST),
        ({"shipDate": "not_a_date"}, HTTPStatus.BAD_REQUEST),
        ({"shipDate": "2024-13-01"}, HTTPStatus.BAD_REQUEST),
        ({"shipDate": "2024-11-41"}, HTTPStatus.BAD_REQUEST),
        ({"shipDate": "1649-11-01"}, HTTPStatus.BAD_REQUEST),
        ({"shipDate": "4024-10-01"}, HTTPStatus.BAD_REQUEST),
        
        ({"status": 123}, HTTPStatus.BAD_REQUEST),
        ({"status": []}, HTTPStatus.BAD_REQUEST),
        
        ({"complete": "string"}, HTTPStatus.BAD_REQUEST),
        ({"complete": 123}, HTTPStatus.BAD_REQUEST),
        ({"complete": []}, HTTPStatus.BAD_REQUEST),
        
        ({"status": "invalid_status"}, HTTPStatus.BAD_REQUEST),
        ({"status": "PLACED"}, HTTPStatus.BAD_REQUEST),
        ({"status": " placed "}, HTTPStatus.BAD_REQUEST),
    
        
        ({"id": 0}, HTTPStatus.BAD_REQUEST),
        ({"id": -1}, HTTPStatus.BAD_REQUEST),
        
        ({"quantity": 1}, HTTPStatus.OK),
        ({"quantity": 999999}, HTTPStatus.OK),
        ({"quantity": 1000000}, HTTPStatus.BAD_REQUEST),
        
        ({"id": 1}, HTTPStatus.OK),
        ({"id": 999999999}, HTTPStatus.OK),
        ({"id": 1000000000}, HTTPStatus.BAD_REQUEST),
        
        ({"status": None}, HTTPStatus.BAD_REQUEST),
        ({"complete": None}, HTTPStatus.BAD_REQUEST),
    ])
    def test_create_order(self, api, order_data_mod, expected_status):
        """Тест для POST /store/order"""
        
        order_data = generate_valid_order()
        
        for key, value in order_data_mod.items():
            order_data[key] = value
        
        response = api.post("/store/order", json=order_data)
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            response_data = response.json()
            
            assert response_data["id"] == order_data["id"]

    
    @pytest.mark.parametrize("duplicate_field", ["id"])
    def test_create_order_duplicate(self, api, duplicate_field):
        """Тест на дубликаты: создание заказа с существующим ID"""
        
        order1 = generate_valid_order()
        response1 = api.post("/store/order", json=order1)
        assert response1.status_code == HTTPStatus.OK
        
        order2 = generate_valid_order()
        order2[duplicate_field] = order1[duplicate_field]
        
        response2 = api.post("/store/order", json=order2)
        
        assert response2.status_code == HTTPStatus.CONFLICT
    
    @pytest.mark.parametrize("future_days", [1, 7, 30, 365])
    def test_create_order_future_ship_date(self, api, future_days):
        """Тест с датой отгрузки в будущем"""
        
        future_date = (datetime.now() + timedelta(days=future_days)).isoformat() + "Z"
        
        order_data = generate_valid_order(shipDate=future_date)
        
        response = api.post("/store/order", json=order_data)
        
        assert response.status_code == HTTPStatus.OK
        assert response.json()["shipDate"] == future_date
    
    @pytest.mark.parametrize("past_days", [1, 30, 365, 1000])
    def test_create_order_past_ship_date(self, api, past_days):
        """Тест с датой отгрузки в прошлом"""
        
        past_date = (datetime.now() - timedelta(days=past_days)).isoformat() + "Z"
        
        order_data = generate_valid_order(shipDate=past_date)
        
        response = api.post("/store/order", json=order_data)
        
        assert response.status_code == HTTPStatus.OK


class TestGetOrderById:
    
    @pytest.mark.parametrize("order_id,expected_status,need_order", [
        (1, HTTPStatus.OK, True),
        (2, HTTPStatus.OK, True),
        (3, HTTPStatus.OK, True),
        (4, HTTPStatus.OK, True),
        (5, HTTPStatus.OK, True),
        
        (11, HTTPStatus.OK, True),
        (12, HTTPStatus.OK, True),
        (20, HTTPStatus.OK, True),
        (100, HTTPStatus.OK, True),
        (999, HTTPStatus.OK, True),
        
        (6, HTTPStatus.BAD_REQUEST, False),
        (7, HTTPStatus.BAD_REQUEST, False),
        (8, HTTPStatus.BAD_REQUEST, False),
        (9, HTTPStatus.BAD_REQUEST, False),
        (10, HTTPStatus.BAD_REQUEST, False),
        
        (4, HTTPStatus.NOT_FOUND, False),
        (15, HTTPStatus.NOT_FOUND, False),
        
        (0, HTTPStatus.BAD_REQUEST, False),
        (-1, HTTPStatus.BAD_REQUEST, False),
        (-100, HTTPStatus.BAD_REQUEST, False),
        
        (6, HTTPStatus.BAD_REQUEST, True),
        (10, HTTPStatus.BAD_REQUEST, True),
        
        (1000000, HTTPStatus.NOT_FOUND, False),
        (1000000, HTTPStatus.NOT_FOUND, True),

        ("abc", HTTPStatus.BAD_REQUEST, False),
        ("12.5", HTTPStatus.BAD_REQUEST, False),
        ("", HTTPStatus.NOT_FOUND, False),
        (" ", HTTPStatus.NOT_FOUND, False),
        ("@#$", HTTPStatus.BAD_REQUEST, False),
        ("null", HTTPStatus.BAD_REQUEST, False),
    ])
    def test_get_order_by_id(self, api, create_order, order_id, expected_status, need_order):
        """Тест для GET /store/order/{orderId}"""
        
        if need_order:
            order = create_order(id=order_id)
        
        response = api.get(f"/store/order/{order_id}")
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            order_data = response.json()
            
            assert order_data["id"] == order["id"]
            assert order_data["petId"] == order["petId"]
            assert order_data["quantity"] == order["quantity"]
            assert order_data["status"] == order["status"]
            assert order_data["complete"] == order["complete"]
            
        elif expected_status == HTTPStatus.NOT_FOUND:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json
            assert "not found" in response_json.get("message", "").lower() or \
                   "not found" in response_json.get("error", "").lower()
        
        elif expected_status == HTTPStatus.BAD_REQUEST:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json


class TestDeleteOrder:
    @pytest.mark.parametrize("order_id,expected_status,need_order", [
        (1, HTTPStatus.OK, True),
        (500, HTTPStatus.OK, True),
        (1000, HTTPStatus.BAD_REQUEST, False),
        (1001, HTTPStatus.BAD_REQUEST, False),
        (998, HTTPStatus.NOT_FOUND, False), 
        
        (0, HTTPStatus.BAD_REQUEST, False),
        (-1, HTTPStatus.BAD_REQUEST, False),
        
        ("abc", HTTPStatus.BAD_REQUEST, False),
        ("12.5", HTTPStatus.BAD_REQUEST, False),
        ("", HTTPStatus.NOT_FOUND, False),
        (" ", HTTPStatus.NOT_FOUND, False),
        ("@#$", HTTPStatus.BAD_REQUEST, False),
        ("null", HTTPStatus.BAD_REQUEST, False),
        ("undefined", HTTPStatus.BAD_REQUEST, False),
    ])
    def test_delete_order(self, api, create_order, order_id, expected_status, need_order):
        """Тест для DELETE /store/order/{orderId}"""
        
        if need_order:
            order = create_order(id=order_id)
        
        response = api.delete(f"/store/order/{order_id}")
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            get_response = api.get(f"/store/order/{order_id}")
            assert get_response.status_code == HTTPStatus.NOT_FOUND
            
            response_json = response.json()
            assert "code" in response_json or "message" in response_json
            assert str(order_id) in response_json.get("message", "")
            
        elif expected_status == HTTPStatus.NOT_FOUND:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json
            assert "not found" in response_json.get("message", "").lower() or \
                   "not found" in response_json.get("error", "").lower()
        
        elif expected_status == HTTPStatus.BAD_REQUEST:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json

class TestGetInventory:

    def test_get_inventory_success(self, api, create_pet):
        """Тест успешного получения инвентаря"""
        
        statuses = ["available", "pending", "sold"]
        created_counts = {}
        
        for status in statuses:
            count = random.randint(2, 5)
            created_counts[status] = count
            for i in range(count):
                create_pet(
                    name=f"{status}_pet_{i}",
                    status=status
                )
        
        response = api.get("/store/inventory")
        
        assert response.status_code == HTTPStatus.OK
        
        inventory = response.json()
        
        assert isinstance(inventory, dict)
        
        for status in statuses:
            assert status in inventory
            assert isinstance(inventory[status], int)
            assert inventory[status] >= created_counts.get(status, 0)
    
    def test_get_inventory_with_no_pets(self, api):
        """Тест инвентаря когда нет питомцев"""
        response = api.get("/store/inventory")
        assert response.status_code == HTTPStatus.OK
