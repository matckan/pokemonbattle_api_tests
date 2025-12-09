import string
from ast import Param

import allure
import requests
import pytest
import random
import ast
from config.api_config import BASE_URL, headers
from data.api_constants import trainer_id
from helpers.file_helpers import load_yaml
from jsonschema import validate
from deepdiff import DeepDiff
from api_client import ApiClient


@allure.suite("Тесты на endpoint /trainers")
class TestGetTrainers:
    def setup_method(self):
        self.session = requests.Session()
        self.api_client = ApiClient(self.session)

    @allure.title("Получение тренеров с фильтром")
    def test__trainers__with_city_filter(self):
        with allure.step("Отправляем GET запрос с фильтром city"):
            params = {'city': 'СПБ'}
            response = self.api_client.get(BASE_URL + 'trainers', params=params)

        with allure.step("Проверяем статус код ответа"):
            assert response.status_code == 200, f"Ожидали 200, вернулся {response.status_code}"

        with allure.step("Проверяем тело ответа"):
            body = response.json()
            assert isinstance(body['data'], list), f"Нет тренеров в городе {params['city']}"
            assert len(body['data']) > 0, f"Нет тренеров в городе {params['city']}"

        with allure.step("Проверяем что все тренеры из города СПБ"):
            for trainer in body['data']:
                actual_city = trainer['city'].lower()
                expected_city = params['city'].lower()
                assert actual_city == expected_city

    @allure.title("Получение тренера по валидному ID")
    def test__get_trainers_id_valid(self):
        with allure.step(f"Отправляем GET запрос для тренера с ID {trainer_id}"):
            response = self.api_client.get(f"{BASE_URL + 'trainers'}/{trainer_id}")

        with allure.step("Проверяем статус код ответа"):
            assert response.status_code == 200, f"Ожидали 200, вернулся {response.status_code}"

        with allure.step("Проверяем что вернулся правильный тренер"):
            response_data = response.json()
            assert response_data['id'] == str(trainer_id)

    @pytest.mark.negative
    @allure.title("Получение тренера по невалидному ID (негативный тест)")
    def test__get_trainers_id_invalid(self):
        with allure.step("Отправляем GET запрос для несуществующего тренера"):
            trainer_id_invalid = 9999999999
            response = self.api_client.get(f"{BASE_URL + 'trainers'}/{trainer_id_invalid}")

        with allure.step("Проверяем статус код 404"):
            assert response.status_code == 404, f"Ожидали 404, вернулся {response.status_code}"

        with allure.step("Проверяем сообщение об ошибке"):
            assert response.json()['message'] == 'Тренер отсутствует'

    @pytest.mark.negative
    @allure.title("Получение тренеров по невалидному городу (негативный тест)")
    def test_invalid_city_filter(self):
        with allure.step("Отправляем GET запрос с невалидным городом"):
            params = {'city': 'INVALID_CITY_123'}
            response = self.api_client.get(BASE_URL + 'trainers', params=params)

        with allure.step("Проверяем статус код ответа"):
            assert response.status_code == 200, f"Ожидали 200, вернулся {response.status_code}"

        with allure.step("Проверяем тело ответа для невалидного города"):
            body = response.json()
            assert 'data' in body, "Ответ должен содержать поле data"
            assert isinstance(body['data'],
                              str), f"Для несуществующего города ожидалась строка, получили: {type(body['data'])}"

        with allure.step("Проверяем сообщение об отсутствии тренеров"):
            expected_message = "Тренеры не найдены"
            assert body[
                       'data'] == expected_message, f"Ожидали сообщение '{expected_message}', получили '{body['data']}'"

    @allure.title("Получение тренеров с фильтром по городу и сортировкой по уровню")
    def test__trainers__with_city_filter_and_sort_by_desc_level(self):
        with allure.step("Отправляем GET запрос с фильтром city и сортировкой"):
            params = {'city': 'СПБ', 'sort': 'desc_level'}
            response = self.api_client.get(BASE_URL + 'trainers', params=params)

        with allure.step("Проверяем статус код ответа"):
            assert response.status_code == 200, f"Ожидали 200, вернулся {response.status_code}"

        with allure.step("Проверяем что все тренеры из города по фильтру"):
            body = response.json()
            for trainer in body['data']:
                actual_city = trainer['city'].lower()
                expected_city = params['city'].lower()
                assert actual_city == expected_city

        with allure.step("Проверяем сортировку по уровню (desc)"):
            if len(body['data']) > 1:
                levels = [int(trainer['level']) for trainer in body['data']]
                assert levels == sorted(levels, reverse=True)


@allure.suite("Тесты на endpoint /pokemons")
class TestPokemons:
    def setup_method(self):
        self.session = requests.Session()
        self.api_client = ApiClient(self.session)

    def get_pokemons_by_trainer_id(self):
        params = {'trainer_id': 48786}
        response = self.api_client.get(BASE_URL + 'pokemons', params=params)
        data = response.json()
        return data

    def knockout_pokemons(self):
        data = self.get_pokemons_by_trainer_id()
        pokemon_status_1 = [pokemon['id'] for pokemon in data['data'] if pokemon['status'] == 1]

        for pokemon_id in pokemon_status_1:
            self.api_client.post(
                BASE_URL + 'pokemons/knockout',
                headers=headers,
                json={"pokemon_id": pokemon_id}
            )

    @allure.title("Нокаутируем покемона и проверяем его статус")
    def test_knockout_pokemons_and_verify_status(self):
        with allure.step("Нокаутируем покемона"):
            self.knockout_pokemons()

        with allure.step("Получаем список покемонов после нокаута"):
            params = {'trainer_id': 48786}
            final_response = self.api_client.get(BASE_URL + 'pokemons', params=params)
            final_data = final_response.json()

        with allure.step("Проверяем что все покемоны имеют статус 0"):
            for pokemon in final_data['data']:
                assert pokemon['status'] == 0, f"Покемон id:{pokemon['id']} имеет статус: {pokemon['status']}"

    def create_pokemons(self):
        self.knockout_pokemons()
        pokemon_names = ["Pikachu", "Bulbasaur", "Charmander", "Squirtle", "Jigglypuff"]
        photo_id = random.randint(1, 100)

        response = self.api_client.post(
            BASE_URL + 'pokemons',
            headers=headers,
            json={
                "name": random.choice(pokemon_names),
                "photo_id": photo_id
            })

        response_data = response.json()
        return response_data['id']

    def get_pokemons_by_id(self, pokemon_id):
        all_pokemons = self.get_pokemons_by_trainer_id()
        for pokemon in all_pokemons['data']:
            if pokemon['id'] == pokemon_id:
                return pokemon
        return None

    @allure.title("Обновление имени покемона через PATCH")
    def test__patch_pokemons_name(self):
        with allure.step("Создаем нового покемона"):
            pokemon_id = self.create_pokemons()

        with allure.step("Генерируем новое случайное имя"):
            random_name = random.choices(string.ascii_letters, k=5)
            new_name = ''.join(random_name)

        with allure.step(f"Обновляем имя покемона {pokemon_id} на {new_name}"):
            response = self.api_client.patch(
                BASE_URL + 'pokemons',
                headers=headers,
                json={
                    "pokemon_id": pokemon_id,
                    "name": new_name
                })

        with allure.step("Проверяем ответ на обновление"):
            assert response.status_code == 200
            patch_data = response.json()
            assert patch_data['message'] == 'Информация о покемоне обновлена'
            assert patch_data['id'] == pokemon_id

        with allure.step("Проверяем что имя обновилось в системе"):
            updated_pokemon_name = self.get_pokemons_by_id(pokemon_id)
            assert updated_pokemon_name['name'] == new_name, \
                f'Ожидали имя: {new_name}, пришло в ответе: {updated_pokemon_name["name"]}'


@allure.suite("Тесты на endpoint /battle")
class TestBattles:
    def setup_method(self):
        self.session = requests.Session()
        self.api_client = ApiClient(self.session)

    @allure.title("Получение списка битв")
    def test__get_battles(self):
        with allure.step("Отправляем GET запрос для получения списка битв"):
            response = self.api_client.get(BASE_URL + 'battle', headers=headers)

        with allure.step("Проверяем статус код ответа"):
            body = response.json()
            assert response.status_code == 200, f'Ожидали статус 200, пришел {response.status_code}, текст ошибки {body["message"]}'

        with allure.step("Валидируем JSON схему ответа"):
            template = load_yaml("battle_get.yml")
            validate(body, template)


@allure.suite("Тесты на endpoint /achievements")
class TestAchievements:
    def setup_method(self):
        self.session = requests.Session()
        self.api_client = ApiClient(self.session)

    @allure.title("Получение достижений (валидный запрос)")
    def test_get_achievements_valid(self):
        with allure.step("Отправляем GET запрос для получения достижений"):
            response = self.api_client.get(BASE_URL + 'achievements', headers=headers)

        with allure.step("Проверяем статус код ответа"):
            assert response.status_code == 200

        with allure.step("Валидируем JSON схему ответа"):
            body = response.json()
            schema = load_yaml("achievements_get.yml")
            validate(body, schema)

        with allure.step("Сравниваем ответ с ожидаемым шаблоном"):
            template = {
                'data': [{'is_reached': False, 'slug': 'beginning'},
                         {'is_reached': False, 'slug': 'out_of_battles'},
                         {'is_reached': False, 'slug': 'self_knockout'},
                         {'slug': 'max_level'},
                         {'is_reached': False, 'slug': 'one_vs_seven'},
                         {'is_reached': False, 'slug': 'five_battles'},
                         {'is_reached': False, 'slug': 'three_defends'}]}

            compare = DeepDiff(template, body,
                               exclude_regex_paths=[r"root\['data'\]\[\d+\]['status']"])
            assert not compare, f'{compare}'

    @allure.title("Получение достижений с невалидным параметром (негативный тест)")
    def test_get_achievements_invalid(self, check):
        with allure.step("Отправляем GET запрос с невалидным параметром is_reached"):
            param = {'is_reached': 111}
            response = self.api_client.get(
                BASE_URL + 'achievements',
                headers=headers,
                params=param
            )

        with allure.step("Проверяем статус код 422"):
            body = response.json()
            assert response.status_code == 422

        with allure.step("Проверяем структуру ошибки"):
            with check:
                assert body["status"] == "error"
            with check:
                assert "Input should be a valid boolean" in body["message"]

        with allure.step("Задание со звездочкой: проверяем детали ошибки"):
            error_list = ast.literal_eval(body["message"])
            assert isinstance(error_list, list)
            error = error_list[0]
            assert error['type'] == 'bool_parsing'
            assert error['msg'] == 'Input should be a valid boolean, unable to interpret input'


@allure.suite("Тесты на прохождение битвы покемонов")
class TestBattlePokemons:
    @allure.title("Битва покемонов: успешное прохождение")
    def test_run_battle_success(self, prepare_and_clear_battle, api_client):
        with allure.step("Находим соперника"):
            response_ready_for_battle = api_client.get(
                BASE_URL + 'pokemons',
                params={"in_pokeball": 1}
            )
            assert response_ready_for_battle.status_code == 200
            body = response_ready_for_battle.json()
            suitable_pokemons = [x for x in body["data"] if x["trainer_id"] != str(trainer_id)]
            enemy_pokemon_id = suitable_pokemons[0]["id"]
        with allure.step("Проводим битву"):
            response_battle = api_client.post(BASE_URL + 'battle', headers=headers,
                                               json={
                                                      "attacking_pokemon": prepare_and_clear_battle,
                                                      "defending_pokemon": enemy_pokemon_id
                                                    }
                                               )
            if response_battle.status_code == 400:
                error_data = response_battle.json()
                error_message = error_data.get("message", "")

                if "лимит боёв исчерпан" in error_message.lower():
                    pytest.skip(f"Достигнут дневной лимит битв: {error_message}")
                else:
                    raise AssertionError(f"Ошибка битвы (400): {error_message}")
            assert response_battle.status_code == 200
            battle_result = response_battle.json()
            assert battle_result["message"] == "Битва проведена"
            assert "message" in battle_result, "В ответе нет ключа 'message'"
            assert "result" in battle_result, "В ответе нет ключа 'result'"
            battle_message_result = battle_result["result"]
            print(f"Результат: {battle_message_result}")
        with allure.step("Анализируем результат битвы"):
            if "победил" in battle_message_result:
                print("Наш покемон ПОБЕДИЛ в битве!")
                allure.attach("Результат: ПОБЕДА", name="Результат битвы",
                              attachment_type=allure.attachment_type.TEXT)

            elif "проиграл" in battle_message_result:
                print("Наш покемон ПРОИГРАЛ в битве")
                allure.attach("Результат: ПОРАЖЕНИЕ", name="Результат битвы",
                              attachment_type=allure.attachment_type.TEXT)

                params = {"trainer_id" : trainer_id, "pokemon_id": prepare_and_clear_battle}
                response = api_client.get(BASE_URL + 'pokemons', params=params)
                pokemon = response.json()["data"][0]

                assert pokemon["in_pokeball"] == 0, "Должен выйти из покебола"
                assert pokemon["status"] == 0, "Должен быть нокаутирован"

