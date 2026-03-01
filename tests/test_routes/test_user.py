import pytest
import urllib.parse

from http import HTTPStatus
from utils import generate_valid_user, generate_user_list

class TestCreateUser:
    
    @pytest.mark.parametrize("user_data_mod,expected_status", [
        # Позитивные тесты
        ({"userStatus": 0, "username_length": 10}, HTTPStatus.OK),
        ({"userStatus": 1, "username_length": 1}, HTTPStatus.OK),
        ({"userStatus": 999999, "username_length": 80}, HTTPStatus.OK),
        
        # Негативные тесты: неверные типы
        ({"id": "string"}, HTTPStatus.BAD_REQUEST),
        ({"id": []}, HTTPStatus.BAD_REQUEST),
        ({"username": 123}, HTTPStatus.BAD_REQUEST),
        ({"email": 123}, HTTPStatus.BAD_REQUEST),
        ({"userStatus": "string"}, HTTPStatus.BAD_REQUEST),
        
        # Негативные тесты: невалидные форматы
        ({"email": ""}, HTTPStatus.BAD_REQUEST),
        ({"email": "notanemail"}, HTTPStatus.BAD_REQUEST),
        ({"email": "user@"}, HTTPStatus.BAD_REQUEST),
        ({"username": ""}, HTTPStatus.BAD_REQUEST),
        ({"username": "user name"}, HTTPStatus.BAD_REQUEST),
        ({"username": "user@name"}, HTTPStatus.BAD_REQUEST),
        ({"phone": ""}, HTTPStatus.BAD_REQUEST),
        ({"phone": "abc"}, HTTPStatus.BAD_REQUEST),
        
        # Граничные значения для строк
        ({"username": "a" * 0}, HTTPStatus.BAD_REQUEST),
        ({"username": "a" * 1}, HTTPStatus.OK),
        ({"username": "a" * 80}, HTTPStatus.OK),
        ({"username": "a" * 81}, HTTPStatus.BAD_REQUEST),
        ({"password": "a" * 0}, HTTPStatus.BAD_REQUEST),
        ({"password": "a" * 1000}, HTTPStatus.OK),  # Может быть OK
        
        # Null значения
        ({"firstName": None}, HTTPStatus.OK),
        ({"lastName": None}, HTTPStatus.OK),
        ({"phone": None}, HTTPStatus.OK),
        
        # Специальные символы
        ({"firstName": "John@#$%"}, HTTPStatus.BAD_REQUEST),
        ({"username": "user!@#"}, HTTPStatus.BAD_REQUEST),
    ])
    def test_create_user(self, api, user_data_mod, expected_status):
        """Тест для POST /user"""
        
        user_data = generate_valid_user()
        
        if "username_length" in user_data_mod:
            length = user_data_mod.pop("username_length")
            user_data["username"] = 'a' * length

        response = api.post("/user", json=user_data)
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            response_data = response.json()
            assert response_data["id"] == user_data["id"]
    
    @pytest.mark.parametrize("duplicate_field", ["id", "username"])
    def test_create_user_duplicate(self, api, duplicate_field):
        """Тест на дубликаты"""

        user1 = generate_valid_user()
        response1 = api.post("/user", json=user1)
        assert response1.status_code == HTTPStatus.OK
        
        user2 = generate_valid_user()
        user2[duplicate_field] = user1[duplicate_field]
        if duplicate_field == "username":
            user2["id"] = user1["id"] + 1
        
        response2 = api.post("/user", json=user2)
        assert response2.status_code in [HTTPStatus.CONFLICT, HTTPStatus.OK]


class TestCreateUserList:
    
    @pytest.mark.parametrize("list_config,expected_status", [
        # Размеры списка
        ({"count": 0}, HTTPStatus.BAD_REQUEST),
        ({"count": 1}, HTTPStatus.OK),
        ({"count": 5}, HTTPStatus.OK),
        ({"count": 10}, HTTPStatus.OK),
        
        # Комбинации полей
        ({"fields": ["id", "username"]}, HTTPStatus.OK),
        ({"fields": ["username", "password"]}, HTTPStatus.OK),
        ({"fields": ["firstName", "lastName"]}, HTTPStatus.OK),
        ({"fields": []}, HTTPStatus.OK),
        
        # Невалидные форматы
        ({"invalid_input": {}}, HTTPStatus.BAD_REQUEST),
        ({"invalid_input": "not a list"}, HTTPStatus.BAD_REQUEST),
        ({"invalid_input": 123}, HTTPStatus.BAD_REQUEST),
        
        # Смесь валидных/невалидных
        ({"valid_count": 2, "invalid_count": 1}, HTTPStatus.BAD_REQUEST),
        ({"valid_count": 0, "invalid_count": 3}, HTTPStatus.BAD_REQUEST),
        
        # Null значения
        ({"null_field": "firstName"}, HTTPStatus.OK),
        ({"null_field": "username"}, HTTPStatus.BAD_REQUEST),
    ])
    def test_create_with_list(self, api, create_user, list_config, expected_status):
        """Унифицированный тест для POST /user/createWithList"""

        if "count" in list_config:
            users = generate_user_list(count=list_config["count"])

        elif "fields" in list_config:
            users = []
            fields = list_config["fields"]
            for i in range(3):
                user = generate_valid_user(username=f"user{i}")
                users.append(user)

        elif "invalid_input" in list_config:
            users = list_config["invalid_input"]

        elif "valid_count" in list_config and "invalid_count" in list_config:
            users = []
            for i in range(list_config["valid_count"]):
                users.append(generate_valid_user(username=f"valid{i}"))
            for i in range(list_config["invalid_count"]):
                users.append({"id": "invalid", "username": 12345})

        elif "null_field" in list_config:
            users = generate_user_list(3)
            users[1][list_config["null_field"]] = None
            
        else:
            users = generate_user_list(3)

        response = api.post("/user/createWithList", json=users)

        assert response.status_code == expected_status

        if expected_status == HTTPStatus.OK and isinstance(users, list) and len(users) > 0:
            if "username" in users[0]:
                get_response = api.get(f"/user/{users[0]['username']}")
                assert get_response.status_code == HTTPStatus.OK


class TestGetUser:
    
    @pytest.mark.parametrize("username,expected_status,need_user", [
    # Валидные username (нужно создать пользователя)
    ("user.name", HTTPStatus.OK, True),
    ("user_name", HTTPStatus.OK, True),
    ("user-name", HTTPStatus.OK, True),
    ("user123", HTTPStatus.OK, True),
    
    # Невалидные символы (пользователя создавать не нужно)
    ("user@name", HTTPStatus.BAD_REQUEST, False),
    ("user#name", HTTPStatus.BAD_REQUEST, False),
    ("user%name", HTTPStatus.BAD_REQUEST, False),
    ("user&name", HTTPStatus.BAD_REQUEST, False),
    ("user?name", HTTPStatus.BAD_REQUEST, False),
    ("user/name", HTTPStatus.BAD_REQUEST, False),
    ("user\\name", HTTPStatus.BAD_REQUEST, False),
    ("user:name", HTTPStatus.BAD_REQUEST, False),
    ("user;name", HTTPStatus.BAD_REQUEST, False),
    ("user,name", HTTPStatus.BAD_REQUEST, False),
    ("user+name", HTTPStatus.BAD_REQUEST, False),
    ("user=name", HTTPStatus.BAD_REQUEST, False),
    ("user name", HTTPStatus.BAD_REQUEST, False),
    
    # Граничные длины
    ("", HTTPStatus.BAD_REQUEST, False),
    ("a" * 1, HTTPStatus.NOT_FOUND, False),
    ("a" * 80, HTTPStatus.OK, True),
    ("a" * 81, HTTPStatus.BAD_REQUEST, False),
    ])
    def test_get_user(self, api, create_user, username, expected_status, need_user):
        """Унифицированный тест для GET /user/{username}"""
        
        if need_user:
            create_user(username=username)
        
        response = api.get(f"/user/{username}")
        
        assert response.status_code == expected_status
        
        if response.status_code == HTTPStatus.OK:
            assert response.json()["username"] == username
        elif response.status_code in [HTTPStatus.BAD_REQUEST, HTTPStatus.NOT_FOUND]:
            assert "message" in response.json() or "error" in response.json()


class TestUpdateUser:
    """
    Тесты для PUT /user/{username} - обновление пользователя
    """
    
    @pytest.mark.parametrize("test_config,expected_status", [
        # Обновление всех полей
        ({
            "username": "existing_user",
            "update_data": {
                "id": 12345,
                "username": "updated_user",
                "firstName": "Updated",
                "lastName": "User",
                "email": "updated@test.com",
                "password": "newpass123",
                "phone": "+79991234567",
                "userStatus": 1
            }
        }, HTTPStatus.OK),
        
        # Обновление только части полей
        ({
            "username": "existing_user",
            "update_data": {
                "firstName": "NewName",
                "lastName": "NewLastName"
            }
        }, HTTPStatus.OK),
        
        # Обновление только email
        ({
            "username": "existing_user",
            "update_data": {
                "email": "newemail@test.com"
            }
        }, HTTPStatus.OK),
        
        # Обновление с тем же username (не меняется)
        ({
            "username": "existing_user",
            "update_data": {
                "username": "existing_user",
                "firstName": "SameUsername"
            }
        }, HTTPStatus.OK),
        
        # Несуществующий пользователь
        ({
            "username": "nonexistent_user_12345",
            "update_data": {
                "firstName": "Updated"
            }
        }, HTTPStatus.NOT_FOUND),

        
        # Не валидные данные
        ({
            "username": "existing_user",
            "update_data": {
                "id": "string_id"
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "id": []
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "userStatus": "active"
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "username": 12345
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "firstName": 123
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "email": 123
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "id": 0
            }
        }, HTTPStatus.OK),
        
        ({
            "username": "existing_user",
            "update_data": {
                "id": 1
            }
        }, HTTPStatus.OK),
        
        ({
            "username": "existing_user",
            "update_data": {
                "id": 999999999
            }
        }, HTTPStatus.OK),
        
        ({
            "username": "existing_user",
            "update_data": {
                "id": -1
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "userStatus": -1
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "firstName": ""
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "firstName": "a" * 1
            }
        }, HTTPStatus.OK),
        
        ({
            "username": "existing_user",
            "update_data": {
                "firstName": "a" * 50
            }
        }, HTTPStatus.OK),
        
        ({
            "username": "existing_user",
            "update_data": {
                "firstName": "a" * 100
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "username": "a" * 1
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "username": "a" * 80
            }
        }, HTTPStatus.OK),
        
        ({
            "username": "existing_user",
            "update_data": {
                "username": "a" * 81
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "firstName": None
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "lastName": None
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "email": None
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "phone": None
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "userStatus": None
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "firstName": "John!@#$%"
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "lastName": "Doe!@#$%"
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "username": "user!@#"
            }
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "existing_user",
            "update_data": {
                "password": "pass!@#123"
            }
        }, HTTPStatus.OK),
    ])
    def test_update_user(self, api, create_user, test_config, expected_status):
        """ Унифицированный тест для PUT /user/{username} """

        username = test_config["username"]
        
        if username == "existing_user":
            user = create_user(username=username)

        json_data = test_config.get("update_data", {})
        
        response = api.put(f"/user/{username}", json=json_data)
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            check_username = json_data.get("username", username)
            
            get_response = api.get(f"/user/{check_username}")
            
            assert get_response.status_code == HTTPStatus.OK
            
            user_data = get_response.json()
            for field, value in json_data.items():
                if field in user_data and value is not None:
                    assert user_data[field] == value
    
    @pytest.mark.parametrize("special_username,expected_status", [
        # Специальные символы в username (в URL)
        ("user@name", HTTPStatus.BAD_REQUEST),
        ("user#name", HTTPStatus.BAD_REQUEST),
        ("user%name", HTTPStatus.BAD_REQUEST),
        ("user&name", HTTPStatus.BAD_REQUEST),
        ("user?name", HTTPStatus.BAD_REQUEST),
        ("user/name", HTTPStatus.BAD_REQUEST),
        ("user\\name", HTTPStatus.BAD_REQUEST),
        ("user:name", HTTPStatus.BAD_REQUEST),
        ("user;name", HTTPStatus.BAD_REQUEST),
        ("user,name", HTTPStatus.BAD_REQUEST),
        ("user+name", HTTPStatus.BAD_REQUEST),
        ("user=name", HTTPStatus.BAD_REQUEST),
        ("user name", HTTPStatus.BAD_REQUEST),
        ("user\tname", HTTPStatus.BAD_REQUEST),
        ("", HTTPStatus.NOT_FOUND),
        ("a" * 81, HTTPStatus.BAD_REQUEST),
    ])
    def test_update_user_special_username(self, api, special_username, expected_status):
        """Тест обновления с специальными символами в username (URL)"""
        
        update_data = {"firstName": "Test"}
        encoded_username = urllib.parse.quote(special_username)

        response = api.put(f"/user/{encoded_username}", json=update_data)
        
        assert response.status_code == expected_status


class TestDeleteUser:
    """
    Тесты для DELETE /user/{username} - удаление пользователя
    """
    
    @pytest.mark.parametrize("test_config,expected_status", [
        # Удаление существующего пользователя
        ({
            "username": "existing_user",
            "should_exist": True
        }, HTTPStatus.OK),
        
        # Удаление несуществующего пользователя
        ({
            "username": "nonexistent_user_12345",
            "should_exist": False
        }, HTTPStatus.NOT_FOUND),
        
        # Пустой username
        ({
            "username": "",
            "should_exist": False
        }, HTTPStatus.NOT_FOUND),
        
        # Минимальная длина
        ({
            "username": "a",
            "should_exist": False
        }, HTTPStatus.NOT_FOUND),
        
        # Максимальная длина
        ({
            "username": "a" * 80,
            "should_exist": False
        }, HTTPStatus.NOT_FOUND),
        
        # Превышение максимальной длины
        ({
            "username": "a" * 81,
            "should_exist": False
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "user@name",
            "should_exist": False
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "user#name",
            "should_exist": False
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "user/name",
            "should_exist": False
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "user\\name",
            "should_exist": False
        }, HTTPStatus.BAD_REQUEST),
        
        ({
            "username": "user name",
            "should_exist": False
        }, HTTPStatus.BAD_REQUEST),
    ])
    def test_delete_user(self, api, create_user, test_config, expected_status):
        """
        Унифицированный тест для DELETE /user/{username}
        
        Примечание: Для тестов с should_exist=True нужно предварительно
        создать пользователя (в реальности через фикстуру)
        """
        
        username = test_config["username"]

        if test_config["should_exist"]:
            user = create_user(username=username)

        response = api.delete(f"/user/{username}")

        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            get_response = api.get(f"/user/{username}")
            
            assert get_response.status_code == HTTPStatus.NOT_FOUND
        
        elif expected_status == HTTPStatus.NOT_FOUND:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json
            assert "not found" in response_json.get("message", "").lower() or \
                   "not found" in response_json.get("error", "").lower()
        
        elif expected_status == HTTPStatus.BAD_REQUEST:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json

