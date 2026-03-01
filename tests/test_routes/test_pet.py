import pytest
from http import HTTPStatus

from utils import generate_valid_pet


class TestCreatePet:
    
    @pytest.mark.parametrize("pet_data_mod,expected_status", [
        ({"status": "available"}, HTTPStatus.OK),
        ({"status": "pending"}, HTTPStatus.OK),
        ({"status": "sold"}, HTTPStatus.OK),
        
        ({"name": "a" * 1}, HTTPStatus.OK),
        ({"name": "a" * 50}, HTTPStatus.OK),
        ({"name": "a" * 100}, HTTPStatus.OK),
        
        ({"id": 1}, HTTPStatus.OK),
        ({"id": 999999999}, HTTPStatus.BAD_REQUEST),
        
        ({"photoUrls": []}, HTTPStatus.BAD_REQUEST),
        ({"photoUrls": ["http://test.com/1.jpg"]}, HTTPStatus.OK),
        ({"photoUrls": ["http://test.com/1.jpg", "http://test.com/2.jpg"]}, HTTPStatus.OK),
        
        ({"tags": []}, HTTPStatus.OK),
        ({"tags": [{"id": 1, "name": "tag1"}]}, HTTPStatus.OK),
        
        ({"id": None}, HTTPStatus.OK),
        ({"name": None}, HTTPStatus.OK),
        ({"photoUrls": None}, HTTPStatus.OK),
        ({"status": None}, HTTPStatus.OK),
        
        ({"id": "string"}, HTTPStatus.BAD_REQUEST),
        ({"id": []}, HTTPStatus.BAD_REQUEST),
        ({"id": {}}, HTTPStatus.BAD_REQUEST),
        ({"id": 1.5}, HTTPStatus.BAD_REQUEST),
        
        ({"name": 123}, HTTPStatus.BAD_REQUEST),
        ({"name": []}, HTTPStatus.BAD_REQUEST),
        ({"name": {}}, HTTPStatus.BAD_REQUEST),
        
        ({"photoUrls": "not_an_array"}, HTTPStatus.BAD_REQUEST),
        ({"photoUrls": 123}, HTTPStatus.BAD_REQUEST),
        ({"photoUrls": [123, 456]}, HTTPStatus.BAD_REQUEST),
        
        ({"status": 123}, HTTPStatus.BAD_REQUEST),
        ({"status": []}, HTTPStatus.BAD_REQUEST),
        
        ({"status": "invalid_status"}, HTTPStatus.BAD_REQUEST),
        ({"status": "AVAILABLE"}, HTTPStatus.BAD_REQUEST),
        ({"status": " available "}, HTTPStatus.BAD_REQUEST),
        
        ({"name": ""}, HTTPStatus.BAD_REQUEST),
        ({"name": "a" * 1000}, HTTPStatus.BAD_REQUEST),
        
        ({"id": 0}, HTTPStatus.BAD_REQUEST),
        ({"id": -1}, HTTPStatus.BAD_REQUEST),
        ({"id": -999999}, HTTPStatus.BAD_REQUEST),
        
        ({"category": None}, HTTPStatus.OK),
        ({"tags": None}, HTTPStatus.OK),
        
        ({"category.id": None}, HTTPStatus.BAD_REQUEST),
        ({"category.name": None}, HTTPStatus.BAD_REQUEST),
        ({"tags[0].id": None}, HTTPStatus.BAD_REQUEST),
        ({"tags[0].name": None}, HTTPStatus.BAD_REQUEST),
        
        ({"name": "Dog!@#$%^&*()"}, HTTPStatus.BAD_REQUEST),
        ({"category.name": "Dogs!@#$%"}, HTTPStatus.BAD_REQUEST),
        ({"tags[0].name": "tag!@#$%"}, HTTPStatus.BAD_REQUEST),
    ])
    def test_create_pet(self, api, pet_data_mod, expected_status):
        """Тест для POST /pet"""
        
        pet_data = generate_valid_pet()
        
        if "category.id" in pet_data_mod:
            pet_data["category"]["id"] = pet_data_mod.pop("category.id")
        if "category.name" in pet_data_mod:
            pet_data["category"]["name"] = pet_data_mod.pop("category.name")
        if "tags[0].id" in pet_data_mod:
            pet_data["tags"][0]["id"] = pet_data_mod.pop("tags[0].id")
        if "tags[0].name" in pet_data_mod:
            pet_data["tags"][0]["name"] = pet_data_mod.pop("tags[0].name")
        
        for key, value in pet_data_mod.items():
            if key in pet_data:
                pet_data[key] = value
        
        response = api.post("/pet", json=pet_data)
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            response_data = response.json()
            assert response_data["id"] == pet_data["id"]
    
    @pytest.mark.parametrize("duplicate_field", ["id"])
    def test_create_pet_duplicate(self, api, create_pet, duplicate_field):
        """Тест на дубликаты: создание питомца с существующим ID"""
        pet1 = create_pet()
        
        pet2 = generate_valid_pet()
        pet2[duplicate_field] = pet1[duplicate_field]
        
        response2 = api.post("/pet", json=pet2)
        
        assert response2.status_code == HTTPStatus.CONFLICT


class TestUpdatePet:
    
    @pytest.mark.parametrize("test_config,expected_status,need_pet", [
        # Обновление всех полей
        ({
            "update_data": {
                "id": "same",  # Будет заменен на ID созданного питомца
                "name": "Updated Dog",
                "category": {"id": 5, "name": "Mammals"},
                "photoUrls": ["https://example.com/new.jpg"],
                "tags": [{"id": 10, "name": "cute"}, {"id": 11, "name": "friendly"}],
                "status": "sold"
            }
        }, HTTPStatus.OK, True),
        
        # Обновление только имени
        ({
            "update_data": {
                "id": "same",
                "name": "New Name Only"
            }
        }, HTTPStatus.OK, True),
        
        # Обновление только статуса
        ({
            "update_data": {
                "id": "same",
                "status": "pending"
            }
        }, HTTPStatus.OK, True),
        
        # Обновление photoUrls
        ({
            "update_data": {
                "id": "same",
                "photoUrls": ["https://example.com/photo1.jpg", "https://example.com/photo2.jpg"]
            }
        }, HTTPStatus.OK, True),
        
        # Обновление tags (полная замена)
        ({
            "update_data": {
                "id": "same",
                "tags": [{"id": 1, "name": "newtag"}]
            }
        }, HTTPStatus.OK, True),
        
        # Обновление с теми же данными (ничего не меняется)
        ({
            "update_data": {
                "id": "same",
                "name": "same",
                "status": "same"
            }
        }, HTTPStatus.OK, True),
        
        ({
            "update_data": {
                "name": "No ID Pet"
                # id отсутствует
            }
        }, HTTPStatus.BAD_REQUEST, False),
        
        ({
            "update_data": {
                "id": 999999999,
                "name": "Non-existent Pet"
            }
        }, HTTPStatus.NOT_FOUND, False),
        
        ({
            "update_data": {
                "id": "same",
                "name": 123
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "photoUrls": "not_an_array"
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "photoUrls": [123, 456]
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "status": 123
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "category": "not_an_object"
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "tags": "not_an_array"
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "tags": [{"id": "string_id", "name": "tag"}]
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "name": ""
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "name": "a" * 1000
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "status": "invalid_status"
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "status": "AVAILABLE"
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "id_value": 0
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "id_value": -1
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "name": "a" * 1
            }
        }, HTTPStatus.OK, True),
        
        ({
            "update_data": {
                "id": "same",
                "name": "a" * 100
            }
        }, HTTPStatus.OK, True),
        
        ({
            "update_data": {
                "id": "same",
                "name": None
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "category": None
            }
        }, HTTPStatus.OK, True),
        
        ({
            "update_data": {
                "id": "same",
                "photoUrls": None
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "tags": None
            }
        }, HTTPStatus.OK, True),
        
        ({
            "update_data": {
                "id": "same",
                "status": None
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "category.id": None
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "category.name": None
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "name": "Dog!@#$%^&*()"
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "category.name": "Dogs!@#$%"
            }
        }, HTTPStatus.BAD_REQUEST, True),
        
        ({
            "update_data": {
                "id": "same",
                "tags[0].name": "tag!@#$%"
            }
        }, HTTPStatus.BAD_REQUEST, True),
    ])
    def test_update_pet(self, api, create_pet, test_config, expected_status, need_pet):
        """Тест для PUT /pet - обновление питомца"""
        
        if need_pet:
            pet = create_pet()
            pet_id = pet["id"]
        else:
            pet_id = None
        
        update_data = test_config["update_data"].copy()
        
        if "id" in update_data and update_data["id"] == "same":
            update_data["id"] = pet_id
        
        if "id_value" in update_data:
            update_data["id"] = update_data.pop("id_value")
        
        if "name" in update_data and update_data["name"] == "same":
            update_data["name"] = pet["name"] if pet else "SameName"
        
        if "status" in update_data and update_data["status"] == "same":
            update_data["status"] = pet["status"] if pet else "available"
        
        if "category.id" in update_data:
            if "category" not in update_data:
                update_data["category"] = {}
            update_data["category"]["id"] = update_data.pop("category.id")
        
        if "category.name" in update_data:
            if "category" not in update_data:
                update_data["category"] = {}
            update_data["category"]["name"] = update_data.pop("category.name")
        
        if "tags[0].name" in update_data:
            if "tags" not in update_data or not update_data["tags"]:
                update_data["tags"] = [{"id": 1, "name": ""}]
            update_data["tags"][0]["name"] = update_data.pop("tags[0].name")
        
        response = api.put("/pet", json=update_data)
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            get_response = api.get(f"/pet/{update_data['id']}")
            
            assert get_response.status_code == HTTPStatus.OK
            
            updated_pet = get_response.json()
            
            for field, value in update_data.items():
                if field in updated_pet and value is not None:
                    if field == "category" and isinstance(value, dict):
                        assert updated_pet["category"]["id"] == value["id"]
                        assert updated_pet["category"]["name"] == value["name"]
                    elif field == "tags" and isinstance(value, list):
                        for i, tag in enumerate(value):
                            if i < len(updated_pet["tags"]):
                                assert updated_pet["tags"][i]["id"] == tag["id"]
                                assert updated_pet["tags"][i]["name"] == tag["name"]
                    else:
                        assert updated_pet[field] == value, f"Field {field} should be {value}, got {updated_pet[field]}"


class TestFindPetByStatus:
    
    @pytest.mark.parametrize("status_param,expected_status,prepare_pets", [
        # Поиск по одному статусу
        ("available", HTTPStatus.OK, {"available": 3, "pending": 0, "sold": 0}),
        ("pending", HTTPStatus.OK, {"available": 0, "pending": 3, "sold": 0}),
        ("sold", HTTPStatus.OK, {"available": 0, "pending": 0, "sold": 3}),

        # Поиск с разными комбинациями статусов
        ("available", HTTPStatus.OK, {"available": 2, "pending": 1, "sold": 1}),
        ("pending", HTTPStatus.OK, {"available": 1, "pending": 2, "sold": 1}),
        ("sold", HTTPStatus.OK, {"available": 1, "pending": 1, "sold": 2}),
        
        # Невалидный статус
        ("invalid", HTTPStatus.BAD_REQUEST, {}),
        ("", HTTPStatus.BAD_REQUEST, {}),
        ("AVAILABLE", HTTPStatus.BAD_REQUEST, {}),
        (" available ", HTTPStatus.BAD_REQUEST, {}),
        ("available,pending", HTTPStatus.BAD_REQUEST, {}),
        
        # ===== ГРАНИЧНЫЕ ТЕСТЫ =====
        ("available", HTTPStatus.OK, {"available": 0, "pending": 0, "sold": 0}),
        ("available", HTTPStatus.OK, {"available": 100, "pending": 0, "sold": 0}),
    ])
    def test_find_pets_by_status(self, api, create_pet, status_param, expected_status, prepare_pets):
        """
        Тест для GET /pet/findByStatus
        
        prepare_pets: словарь с количеством питомцев каждого статуса для создания
        например: {"available": 3, "pending": 2, "sold": 1}
        """
        
        created_pets = []
        for status, count in prepare_pets.items():
            for i in range(count):
                pet = create_pet(
                    name=f"{status}_pet_{i}",
                    status=status
                )
                created_pets.append(pet)
        
        response = api.get("/pet/findByStatus", params={"status": status_param})
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            pets = response.json()
            
            assert isinstance(pets, list)
            
            expected_count = prepare_pets.get(status_param, 0)
            assert len(pets) == expected_count
            
            if pets:
                for pet in pets:
                    assert pet["status"] == status_param
    
    @pytest.mark.parametrize("invalid_param", [
        "status=invalid",
        "status=",
        "status=available,pending",
        "status=AVAILABLE",
        "status= available ",
        "status=available&status=pending",
        "",
        " ",
        "status=" * 10,
    ])
    def test_find_pets_by_status_invalid_params(self, api, invalid_param):
        """Тест с невалидными параметрами запроса"""
        
        if "=" in invalid_param:
            key, value = invalid_param.split("=", 1)
            params = {key: value}
        else:
            params = {"status": invalid_param}
        
        response = api.get("/pet/findByStatus", params=params)
        
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "message" in response.json() or "error" in response.json()
    
    def test_find_pets_by_status_no_params(self, api):
        """Тест запроса без параметров"""
        
        response = api.get("/pet/findByStatus")
        
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "message" in response.json() or "error" in response.json()


class TestFindPetByTags:
    
    @pytest.mark.parametrize("tags_param,expected_status,prepare_pets", [
        # Поиск по одному тегу
        ("cute", HTTPStatus.OK, {
            "pets_with_tags": {
                "cute": 3,
                "fluffy": 0,
                "friendly": 0
            }
        }),
        
        # Поиск по нескольким тегам
        ("cute,fluffy", HTTPStatus.OK, {
            "pets_with_tags": {
                "cute": 2,
                "fluffy": 2,
                "friendly": 1
            }
        }),
        
        ("friendly,lazy", HTTPStatus.OK, {
            "pets_with_tags": {
                "cute": 1,
                "fluffy": 1,
                "friendly": 2,
                "lazy": 2
            }
        }),
        
        # Поиск когда все питомцы имеют искомые теги
        ("cute,fluffy", HTTPStatus.OK, {
            "pets_with_tags": {
                "cute": 2,
                "fluffy": 2
            }
        }),
        
        # Поиск когда некоторые питомцы имеют искомые теги
        ("cute", HTTPStatus.OK, {
            "pets_with_tags": {
                "cute": 2,
                "fluffy": 3,
                "friendly": 1
            }
        }),
        
        # Поиск когда питомцев с такими тегами нет
        ("nonexistent", HTTPStatus.OK, {
            "pets_with_tags": {
                "cute": 2,
                "fluffy": 2
            }
        }),
        
        # Поиск с разным количеством тегов
        ("tag1", HTTPStatus.OK, {
            "pets_with_tags": {
                "tag1": 1,
                "tag2": 1,
                "tag3": 1
            }
        }),
        
        ("tag1,tag2", HTTPStatus.OK, {
            "pets_with_tags": {
                "tag1": 1,
                "tag2": 1,
                "tag3": 1
            }
        }),
        
        ("tag1,tag2,tag3", HTTPStatus.OK, {
            "pets_with_tags": {
                "tag1": 1,
                "tag2": 1,
                "tag3": 1
            }
        }),
        
        # Пустые параметры
        ("", HTTPStatus.BAD_REQUEST, {}),
        (" ", HTTPStatus.BAD_REQUEST, {}),
        
        # Неверный формат
        ("cute,", HTTPStatus.BAD_REQUEST, {}),
        (",cute", HTTPStatus.BAD_REQUEST, {}),
        ("cute,,fluffy", HTTPStatus.BAD_REQUEST, {}),
        
        # Спецсимволы
        ("cute@dog", HTTPStatus.BAD_REQUEST, {}),
        ("cute#dog", HTTPStatus.BAD_REQUEST, {}),
        ("cute dog", HTTPStatus.BAD_REQUEST, {}),
        
        # Верхний регистр
        ("CUTE", HTTPStatus.BAD_REQUEST, {}),
        ("Cute,Fluffy", HTTPStatus.BAD_REQUEST, {}),
        
        # Много тегов
        ("tag1,tag2,tag3,tag4,tag5,tag6,tag7,tag8,tag9,tag10", HTTPStatus.OK, {
            "pets_with_tags": {
                "tag1": 1, "tag2": 1, "tag3": 1, "tag4": 1, "tag5": 1
            }
        }),
        
        # Очень длинный тег
        ("a" * 100, HTTPStatus.OK, {
            "pets_with_tags": {
                "a" * 100: 1,
                "cute": 1
            }
        }),
        
        # Пустой результат
        ("cute", HTTPStatus.OK, {
            "pets_with_tags": {
                "fluffy": 3,
                "friendly": 2
            }
        }),
    ])
    def test_find_pets_by_tags(self, api, create_pet, tags_param, expected_status, prepare_pets):
        """
        Тест для GET /pet/findByTags
        
        prepare_pets: словарь с количеством питомцев для каждого тега
        например: {"cute": 2, "fluffy": 1} - создаст питомцев с этими тегами
        """
        
        created_pets_by_tag = {}
        
        if "pets_with_tags" in prepare_pets:
            for tag, count in prepare_pets["pets_with_tags"].items():
                created_pets_by_tag[tag] = []
                for i in range(count):
                    pet = create_pet(
                        name=f"{tag}_pet_{i}",
                        tags=[{"id": i+1, "name": tag}]
                    )
                    created_pets_by_tag[tag].append(pet)
        
        response = api.get("/pet/findByTags", params={"tags": tags_param})
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            pets = response.json()
            
            assert isinstance(pets, list)
            
            if not tags_param or tags_param.isspace():
                return
            
            search_tags = [tag.strip() for tag in tags_param.split(",") if tag.strip()]
            
            expected_pet_ids = set()
            for tag in search_tags:
                if tag in created_pets_by_tag:
                    for pet in created_pets_by_tag[tag]:
                        expected_pet_ids.add(pet["id"])
            
            actual_pet_ids = {pet["id"] for pet in pets}
            
            for pet_id in expected_pet_ids:
                assert pet_id in actual_pet_ids
            
    
    @pytest.mark.parametrize("invalid_param", [
        "tags=invalid@tag",
        "tags=",
        "tags= ",
        "tags=cute,",
        "tags=,cute",
        "tags=cute,,fluffy",
        "tags=CUTE",
        "tags=cute,FLUFFY",
        "tags=cute%20dog",
        "tags=" * 10,
    ])
    def test_find_pets_by_tags_invalid_params(self, api, invalid_param):
        """Тест с невалидными параметрами запроса"""
        
        if "=" in invalid_param:
            key, value = invalid_param.split("=", 1)
            params = {key: value}
        else:
            params = {"tags": invalid_param}
        
        response = api.get("/pet/findByTags", params=params)

        assert response.status_code == HTTPStatus.BAD_REQUEST
    
    def test_find_pets_by_tags_no_params(self, api):
        """Тест запроса без параметров"""
        
        response = api.get("/pet/findByTags")
        
        assert response.status_code == HTTPStatus.BAD_REQUEST
        assert "message" in response.json() or "error" in response.json()



class TestGetPetById:

    
    @pytest.mark.parametrize("pet_id,expected_status,need_pet", [
        # Существующий питомец
        ("existing", HTTPStatus.OK, True),
        
        # Несуществующий ID
        (8, HTTPStatus.NOT_FOUND, False),
        (999999999, HTTPStatus.NOT_FOUND, False),
        (0, HTTPStatus.NOT_FOUND, False),
        (-1, HTTPStatus.NOT_FOUND, False),
        
        (1, HTTPStatus.NOT_FOUND, False),
        (999999999, HTTPStatus.NOT_FOUND, False),
        
        ("abc", HTTPStatus.BAD_REQUEST, False),
        ("12.5", HTTPStatus.BAD_REQUEST, False),
        ("", HTTPStatus.NOT_FOUND, False),
        (" ", HTTPStatus.NOT_FOUND, False),
        ("@#$", HTTPStatus.BAD_REQUEST, False),
        ("null", HTTPStatus.BAD_REQUEST, False),
        ("undefined", HTTPStatus.BAD_REQUEST, False),
    ])
    def test_get_pet_by_id(self, api, create_pet, pet_id, expected_status, need_pet):
        """Тест для GET /pet/{petId}"""
        
        if need_pet:
            pet = create_pet()
            pet_id = pet["id"]
        
        response = api.get(f"/pet/{pet_id}")
        
        assert response.status_code == expected_status


class TestDeletePet:
    """
    Тесты для DELETE /pet/{petId} - удаление питомца по ID
    """
    
    @pytest.mark.parametrize("pet_id,expected_status,need_pet", [
        # Удаление существующего питомца
        ("existing", HTTPStatus.OK, True),
        
        # Удаление несуществующего питомца
        (999999999, HTTPStatus.NOT_FOUND, False),
        (0, HTTPStatus.NOT_FOUND, False),
        (-1, HTTPStatus.NOT_FOUND, False),
        
        (1, HTTPStatus.NOT_FOUND, False),
        (999999999, HTTPStatus.NOT_FOUND, False),
        
        ("abc", HTTPStatus.BAD_REQUEST, False),
        ("12.5", HTTPStatus.BAD_REQUEST, False),
        ("", HTTPStatus.NOT_FOUND, False),
        (" ", HTTPStatus.NOT_FOUND, False),
        ("@#$", HTTPStatus.BAD_REQUEST, False),
        ("null", HTTPStatus.BAD_REQUEST, False),
        ("undefined", HTTPStatus.BAD_REQUEST, False),
    ])
    def test_delete_pet(self, api, create_pet, pet_id, expected_status, need_pet):
        """Тест для DELETE /pet/{petId}"""
        
        if need_pet:
            pet = create_pet()
            pet_id = pet["id"]
        
        response = api.delete(f"/pet/{pet_id}")
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            get_response = api.get(f"/pet/{pet_id}")
            assert get_response.status_code == HTTPStatus.NOT_FOUND
            
        elif expected_status == HTTPStatus.NOT_FOUND:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json
            assert "not found" in response_json.get("message", "").lower() or \
                   "not found" in response_json.get("error", "").lower()
        
        elif expected_status == HTTPStatus.BAD_REQUEST:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json


class TestUploadPetImage:
    
    @pytest.mark.parametrize("pet_id,file_content,expected_status,need_pet", [
        # Загрузка изображения для существующего питомца
        ("existing", "fake_image_content_123", HTTPStatus.OK, True),
        
        # Загрузка для несуществующего питомца
        (999999999, "fake_image_content", HTTPStatus.NOT_FOUND, False),
        (0, "fake_image_content", HTTPStatus.NOT_FOUND, False),
        (-1, "fake_image_content", HTTPStatus.NOT_FOUND, False),
        
        ("existing", "", HTTPStatus.OK, True),
        
        # Не валидный формат
        ("abc", "image_content", HTTPStatus.BAD_REQUEST, False),
        ("12.5", "image_content", HTTPStatus.BAD_REQUEST, False),
        ("", "image_content", HTTPStatus.NOT_FOUND, False),
        (" ", "image_content", HTTPStatus.NOT_FOUND, False),
        ("@#$", "image_content", HTTPStatus.BAD_REQUEST, False),
    ])
    def test_upload_pet_image(self, api, create_pet, pet_id, file_content, expected_status, need_pet):
        """Тест для POST /pet/{petId}/uploadImage"""
        
        if need_pet:
            pet = create_pet()
            pet_id = pet["id"]
        
        files = {
            'file': ('test_image.jpg', file_content, 'image/jpeg')
        }
        response = api.post(f"/pet/{pet_id}/uploadImage", files=files)
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            response_json = response.json()
            
            assert "code" in response_json
            assert "type" in response_json
            assert "message" in response_json
            
            assert response_json["code"] == 200
            assert isinstance(response_json["type"], str)
            assert isinstance(response_json["message"], str)
            
            assert any(word in response_json["message"].lower() 
                for word in ["uploaded", "success", "added"])
            
        elif expected_status == HTTPStatus.NOT_FOUND:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json
            assert "Pet not found" in response_json.get("message", "").lower() or \
                   "Pet not found" in response_json.get("error", "").lower()
        
        elif expected_status == HTTPStatus.BAD_REQUEST:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json
    
    @pytest.mark.parametrize("filename,content_type", [
        ("test.jpg", "image/jpeg"),
        ("test.png", "image/png"),
        ("test.gif", "image/gif"),
        ("test.webp", "image/webp"),
        ("test.bmp", "image/bmp"),
        ("test.txt", "text/plain"),
        ("test.pdf", "application/pdf"),
        ("test", "application/octet-stream"),
    ])
    def test_upload_pet_image_different_formats(self, api, create_pet, filename, content_type):
        """Тест загрузки файлов разных форматов"""
        
        pet = create_pet()
        pet_id = pet["id"]
        
        files = {
            'file': (filename, "fake_image_content", content_type)
        }
        
        response = api.post(f"/pet/{pet_id}/uploadImage", files=files)
        
        # Должен быть OK даже для не-изображений, не очень понятно какие форматы допустимы.
        assert response.status_code in [HTTPStatus.OK, HTTPStatus.BAD_REQUEST]
    
    def test_upload_pet_image_without_file(self, api, create_pet):
        """Тест запроса без файла"""
        
        pet = create_pet()
        pet_id = pet["id"]
        
        response = api.post(f"/pet/{pet_id}/uploadImage", data={})
        
        assert response.status_code == HTTPStatus.BAD_REQUEST
    
    def test_upload_pet_image_additional_metadata(self, api, create_pet):
        """Тест загрузки с дополнительными метаданными"""
        
        pet = create_pet()
        pet_id = pet["id"]

        files = {
            'file': ('test.jpg', 'image_content', 'image/jpeg')
        }
        data = {
            'description': 'Profile picture',
            'tags': 'cute,dog'
        }
        
        response = api.post(f"/pet/{pet_id}/uploadImage", data=data, files=files)
        
        assert response.status_code == HTTPStatus.OK


class TestUpdatePetWithForm:

    @pytest.mark.parametrize("pet_id,form_data,expected_status,need_pet", [
        # Обновление имени и статуса
        ("existing", {"name": "New Dog Name", "status": "sold"}, HTTPStatus.OK, True),
        ("existing", {"name": "Cute Pet", "status": "pending"}, HTTPStatus.OK, True),
        ("existing", {"name": "Available Pet", "status": "available"}, HTTPStatus.OK, True),
        
        # Граничные значения длины имени
        ("existing", {"name": "a" * 1, "status": "available"}, HTTPStatus.OK, True),
        ("existing", {"name": "a" * 50, "status": "available"}, HTTPStatus.OK, True),
        ("existing", {"name": "a" * 100, "status": "available"}, HTTPStatus.OK, True),
        
        # Несуществующий питомец
        (999999999, {"name": "New Name", "status": "available"}, HTTPStatus.NOT_FOUND, False),
        (0, {"name": "New Name", "status": "available"}, HTTPStatus.NOT_FOUND, False),
        (-1, {"name": "New Name", "status": "available"}, HTTPStatus.NOT_FOUND, False),
        
        # Отсутствие обязательных полей
        ("existing", {"name": "Only Name"}, HTTPStatus.BAD_REQUEST, True),
        ("existing", {"status": "sold"}, HTTPStatus.BAD_REQUEST, True),
        ("existing", {}, HTTPStatus.BAD_REQUEST, True),
        
        # Пустые значения
        ("existing", {"name": "", "status": "available"}, HTTPStatus.BAD_REQUEST, True),
        ("existing", {"name": "New Name", "status": ""}, HTTPStatus.BAD_REQUEST, True),
        ("existing", {"name": "", "status": ""}, HTTPStatus.BAD_REQUEST, True),
        
        # Невалидный статус
        ("existing", {"name": "New Name", "status": "invalid"}, HTTPStatus.BAD_REQUEST, True),
        ("existing", {"name": "New Name", "status": "AVAILABLE"}, HTTPStatus.BAD_REQUEST, True),
        ("existing", {"name": "New Name", "status": " available "}, HTTPStatus.BAD_REQUEST, True),
        
        # Слишком длинное имя
        ("existing", {"name": "a" * 1000, "status": "available"}, HTTPStatus.BAD_REQUEST, True),
        
        # Невалидный формат
        ("abc", {"name": "New Name", "status": "available"}, HTTPStatus.BAD_REQUEST, False),
        ("12.5", {"name": "New Name", "status": "available"}, HTTPStatus.BAD_REQUEST, False),
        ("", {"name": "New Name", "status": "available"}, HTTPStatus.NOT_FOUND, False),
        (" ", {"name": "New Name", "status": "available"}, HTTPStatus.NOT_FOUND, False),
        ("@#$", {"name": "New Name", "status": "available"}, HTTPStatus.BAD_REQUEST, False),
    ])
    def test_update_pet_with_form(self, api, create_pet, pet_id, form_data, expected_status, need_pet):
        """Тест для POST /pet/{petId} - обновление через форму"""
        
        if need_pet:
            pet = create_pet()
            pet_id = pet["id"]
            original_name = pet["name"]
            original_status = pet["status"]
        
        response = api.post(f"/pet/{pet_id}", data=form_data)
        
        assert response.status_code == expected_status
        
        if expected_status == HTTPStatus.OK:
            get_response = api.get(f"/pet/{pet_id}")
            assert get_response.status_code == HTTPStatus.OK
            
            updated_pet = get_response.json()
            assert updated_pet["name"] == form_data["name"]
            assert updated_pet["status"] == form_data["status"]
            
            assert updated_pet["id"] == pet["id"]
            assert updated_pet["category"] == pet["category"]
            assert updated_pet["photoUrls"] == pet["photoUrls"]
            assert updated_pet["tags"] == pet["tags"]
            
        elif expected_status == HTTPStatus.NOT_FOUND:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json
            assert "not found" in response_json.get("message", "").lower() or \
                   "not found" in response_json.get("error", "").lower()
        
        elif expected_status == HTTPStatus.BAD_REQUEST:
            response_json = response.json()
            assert "message" in response_json or "error" in response_json
    
    def test_update_pet_with_form_same_values(self, api, create_pet):
        """Тест обновления с теми же значениями"""
        
        pet = create_pet()
        pet_id = pet["id"]
        
        form_data = {
            "name": pet["name"],
            "status": pet["status"]
        }
        
        response = api.post(f"/pet/{pet_id}", data=form_data)
        
        assert response.status_code == HTTPStatus.OK
        
        get_response = api.get(f"/pet/{pet_id}")
        assert get_response.status_code == HTTPStatus.OK
        assert get_response.json() == pet
