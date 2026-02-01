import string
import allure
import requests
import pytest
import random
import ast
from config.api_config import POKEMON_API_URL, headers
from data.api_constants import trainer_id
from helpers.file_helpers import load_yaml
from jsonschema import validate
from deepdiff import DeepDiff
from api_client import ApiClient


@allure.suite("Тесты на endpoint /trainers")
class TestGetTrainers:
    @pytest.mark.api
    def setup_method(self):
        self.session = requests.Session()
        self.api_client = ApiClient(self.session, base_url=POKEMON_API_URL)

    @allure.title("Получение тренеров с фильтром")
    def test__trainers__with_city_filter(self):
        params = {'city': 'СПБ'}
        response = self.api_client.get("trainers", params=params)
        assert response.status_code == 200

        body = response.json()
        assert isinstance(body['data'], list)
        assert len(body['data']) > 0

        for trainer in body['data']:
            actual_city = trainer['city'].lower()
            expected_city = params['city'].lower()
            assert actual_city == expected_city

    @allure.title("Получение тренера по валидному ID")
    def test__get_trainers_id_valid(self):
        response = self.api_client.get(f"trainers/{trainer_id}")
        assert response.status_code == 200

        response_data = response.json()
        assert response_data['id'] == str(trainer_id)

    @pytest.mark.negative
    @allure.title("Получение тренера по невалидному ID (негативный тест)")
    def test__get_trainers_id_invalid(self):
        trainer_id_invalid = 9999999999
        response = self.api_client.get(f"trainers/{trainer_id_invalid}")

        assert response.status_code == 404
        assert response.json()['message'] == 'Тренер отсутствует'

    @pytest.mark.negative
    @allure.title("Получение тренеров по невалидному городу (негативный тест)")
    def test_invalid_city_filter(self):
        params = {'city': 'INVALID_CITY_123'}
        response = self.api_client.get("trainers", params=params)

        assert response.status_code == 200

        body = response.json()
        assert 'data' in body
        assert isinstance(body['data'], str)
        assert body['data'] == "Тренеры не найдены"

    @allure.title("Получение тренеров с фильтром по городу и сортировкой по уровню")
    def test__trainers__with_city_filter_and_sort_by_desc_level(self):
        params = {'city': 'СПБ', 'sort': 'desc_level'}
        response = self.api_client.get("trainers", params=params)

        assert response.status_code == 200

        body = response.json()
        for trainer in body['data']:
            actual_city = trainer['city'].lower()
            expected_city = params['city'].lower()
            assert actual_city == expected_city

        if len(body['data']) > 1:
            levels = [int(trainer['level']) for trainer in body['data']]
            assert levels == sorted(levels, reverse=True)


@allure.suite("Тесты на endpoint /pokemons")
class TestPokemons:
    def setup_method(self):
        self.session = requests.Session()
        self.api_client = ApiClient(self.session, base_url=POKEMON_API_URL)

    def get_pokemons_by_trainer_id(self):
        params = {'trainer_id': 48786}
        response = self.api_client.get("pokemons", params=params)
        return response.json()

    def knockout_pokemons(self):
        data = self.get_pokemons_by_trainer_id()
        pokemon_status_1 = [pokemon['id'] for pokemon in data['data'] if pokemon['status'] == 1]

        for pokemon_id in pokemon_status_1:
            self.api_client.post(
                "pokemons/knockout",
                headers=headers,
                json={"pokemon_id": pokemon_id}
            )

    @allure.title("Нокаутируем покемона и проверяем его статус")
    def test_knockout_pokemons_and_verify_status(self):
        self.knockout_pokemons()

        params = {'trainer_id': 48786}
        final_response = self.api_client.get("pokemons", params=params)
        final_data = final_response.json()

        for pokemon in final_data['data']:
            assert pokemon['status'] == 0

    def create_pokemons(self):
        self.knockout_pokemons()
        pokemon_names = ["Pikachu", "Bulbasaur", "Charmander", "Squirtle", "Jigglypuff"]
        photo_id = random.randint(1, 100)

        response = self.api_client.post(
            "pokemons",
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
        pokemon_id = self.create_pokemons()

        random_name = random.choices(string.ascii_letters, k=5)
        new_name = ''.join(random_name)

        response = self.api_client.patch(
            "pokemons",
            headers=headers,
            json={
                "pokemon_id": pokemon_id,
                "name": new_name
            })

        assert response.status_code == 200
        patch_data = response.json()
        assert patch_data['message'] == 'Информация о покемоне обновлена'
        assert patch_data['id'] == pokemon_id

        updated_pokemon_name = self.get_pokemons_by_id(pokemon_id)
        assert updated_pokemon_name['name'] == new_name


@allure.suite("Тесты на endpoint /battle")
class TestBattles:
    def setup_method(self):
        self.session = requests.Session()
        self.api_client = ApiClient(self.session, base_url=POKEMON_API_URL)

    @allure.title("Получение списка битв")
    def test__get_battles(self):
        response = self.api_client.get("battle", headers=headers)

        body = response.json()
        assert response.status_code == 200

        template = load_yaml("battle_get.yml")
        validate(body, template)


@allure.suite("Тесты на endpoint /achievements")
class TestAchievements:
    def setup_method(self):
        self.session = requests.Session()
        self.api_client = ApiClient(self.session, base_url=POKEMON_API_URL)

    @allure.title("Получение достижений (валидный запрос)")
    def test_get_achievements_valid(self):
        response = self.api_client.get("achievements", headers=headers)
        assert response.status_code == 200

        body = response.json()
        schema = load_yaml("achievements_get.yml")
        validate(body, schema)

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
        assert not compare

    @allure.title("Получение достижений с невалидным параметром (негативный тест)")
    def test_get_achievements_invalid(self, check):
        param = {'is_reached': 111}
        response = self.api_client.get(
            "achievements",
            headers=headers,
            params=param
        )

        body = response.json()
        assert response.status_code == 422

        with check:
            assert body["status"] == "error"
        with check:
            assert "Input should be a valid boolean" in body["message"]

        error_list = ast.literal_eval(body["message"])
        assert isinstance(error_list, list)
        error = error_list[0]
        assert error['type'] == 'bool_parsing'
        assert error['msg'] == 'Input should be a valid boolean, unable to interpret input'


@allure.suite("Тесты на прохождение битвы покемонов")
class TestBattlePokemons:
    @allure.title("Битва покемонов: проверка результата и состояния")
    def test_battle_result_and_pokemon_status(self, prepare_and_clear_battle, pokemon_api_client):
        attacking_pokemon_id = prepare_and_clear_battle

        response = pokemon_api_client.get("pokemons", params={"in_pokeball": 1})
        assert response.status_code == 200

        body = response.json()
        suitable_pokemons = [x for x in body["data"] if x["trainer_id"] != str(trainer_id)]

        if not suitable_pokemons:
            pytest.skip("Нет доступных соперников для битвы")

        enemy_pokemon_id = suitable_pokemons[0]["id"]

        response_battle = pokemon_api_client.post(
            "battle",
            headers=headers,
            json={
                "attacking_pokemon": attacking_pokemon_id,
                "defending_pokemon": enemy_pokemon_id
            }
        )

        if response_battle.status_code == 400:
            error_data = response_battle.json()
            if "лимит боёв исчерпан" in error_data.get("message", "").lower():
                pytest.skip(f"Достигнут лимит битв: {error_data['message']}")

        assert response_battle.status_code == 200

        battle_result = response_battle.json()
        assert "message" in battle_result
        assert "result" in battle_result

        battle_message_result = battle_result["result"]
        print(f"Результат: {battle_message_result}")

        if "победил" in battle_message_result:
            print("Наш покемон ПОБЕДИЛ в битве!")
            allure.attach("Результат: ПОБЕДА", name="Результат битвы",
                          attachment_type=allure.attachment_type.TEXT)

        elif "проиграл" in battle_message_result:
            print("Наш покемон ПРОИГРАЛ в битве")
            allure.attach("Результат: ПОРАЖЕНИЕ", name="Результат битвы",
                          attachment_type=allure.attachment_type.TEXT)

            import time
            time.sleep(1)

            params = {"trainer_id": trainer_id, "id": attacking_pokemon_id}
            response = pokemon_api_client.get("pokemons", params=params)
            pokemon = response.json()["data"][0]

            assert pokemon["in_pokeball"] == 0, "Должен выйти из покебола"
            assert pokemon["status"] == 0, "Должен быть нокаутирован"