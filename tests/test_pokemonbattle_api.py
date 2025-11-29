import string
import requests
import pytest
import random

from config.api_config import BASE_URL, headers
from data.api_constants import trainer_id


class TestGetTrainers:


    def setup_method(self):
        self.session = requests.Session()


    def test__trainers__with_city_filter(self):

        params = {'city': 'СПБ'}
        response = self.session.get(BASE_URL + 'trainers', params=params)

        assert response.status_code == 200, f"Ожидали 200, вернулся {response.status_code}"

        body = response.json()

        assert isinstance(body['data'], list), f"Нет тренеров в городе {params['city']}"

        assert len(body['data']) > 0, f"Нет тренеров в городе {params['city']}"

        for trainer in body['data']:
            actual_city = trainer['city'].lower()
            expected_city = params['city'].lower()
            assert actual_city == expected_city


    def test__get_trainers_id_valid(self):

        response = self.session.get(f"{BASE_URL + 'trainers'}/{trainer_id}")


        assert response.status_code == 200, f"Ожидали 200, вернулся {response.status_code}"
        response = response.json()
        assert response['id'] == str(trainer_id)


    @pytest.mark.negative
    def test__get_trainers_id_invalid(self):

        trainer_id_invalid = 9999999999
        response = self.session.get(f"{BASE_URL + 'trainers'}/{trainer_id_invalid}")

        assert response.status_code == 404, f"Ожидали 404, вернулся {response.status_code}"
        assert response.json()['message'] == 'Тренер отсутствует'


    @pytest.mark.negative
    def test_invalid_city_filter(self):
        params = {'city': 'INVALID_CITY_123'}
        response = self.session.get(BASE_URL + 'trainers', params=params)

        assert response.status_code == 200, f"Ожидали 200, вернулся {response.status_code}"

        body = response.json()

        assert 'data' in body, "Ответ должен содержать поле data"
        assert isinstance(body['data'],
                          str), f"Для несуществующего города ожидалась строка, получили: {type(body['data'])}"

        expected_message = "Тренеры не найдены"
        assert body['data'] == expected_message, f"Ожидали сообщение '{expected_message}', получили '{body['data']}'"




    def test__trainers__with_city_filter_and_sort_by_desc_level(self):

        params = {'city': 'СПБ',
                  'sort': 'desc_level'}

        response = self.session.get(BASE_URL + 'trainers', params=params)

        assert response.status_code == 200, f"Ожидали 200, вернулся {response.status_code}"

        body = response.json()

        for trainer in body['data']:
            actual_city = trainer['city'].lower()
            expected_city = params['city'].lower()
            assert actual_city == expected_city

        if len(body['data']) > 1:

            levels = [int(trainer['level']) for trainer in body['data']]

            assert levels == sorted(levels, reverse=True)


class TestPokemons:


    def setup_method(self):
        self.session = requests.Session()


    def get_pokemons_by_trainer_id(self):
        params = {'trainer_id': 48786}
        response = self.session.get(BASE_URL + 'pokemons', params=params)
        data = response.json()
        return data



    def knockout_pokemons(self):
        data = self.get_pokemons_by_trainer_id()

        pokemon_status_1 = [pokemon['id'] for pokemon in data['data'] if pokemon['status'] == 1]

        for pokemon_id in pokemon_status_1:
            self.session.post(
                BASE_URL + 'pokemons/knockout',
                headers=headers,
                json={"pokemon_id": pokemon_id}
            )

    def test_knockout_pokemons_and_verify_status(self):

        self.knockout_pokemons()

        params = {'trainer_id': 48786}
        final_response = self.session.get(BASE_URL + 'pokemons', params=params)
        final_data = final_response.json()

        for pokemon in final_data['data']:
            assert pokemon['status'] == 0, f"Покемон id:{pokemon['id']} имеет статус: {pokemon['status']}"


    def create_pokemons(self):
        self.knockout_pokemons()
        pokemon_names = ["Pikachu", "Bulbasaur", "Charmander", "Squirtle", "Jigglypuff"]
        photo_id = random.randint(1, 100)

        response = self.session.post(BASE_URL + 'pokemons', headers=headers,
                                     json=
                                        {
                                          "name": random.choice(pokemon_names),
                                          "photo_id": photo_id
                                        }
                                     )
        response = response.json()

        return response['id']


    def get_pokemons_by_id(self, pokemon_id):
        all_pokemons = self.get_pokemons_by_trainer_id()

        for pokemon in all_pokemons['data']:
            if pokemon['id'] == pokemon_id:
                return pokemon
        return None


    @pytest.mark.skip("Задание 2.3")
    def test__patch_pokemons_name(self):
        pokemon_id = self.create_pokemons()
        random_name = random.choices(string.ascii_letters, k=5)
        new_name = ''.join(random_name)

        response = self.session.patch(BASE_URL + 'pokemons',
                                      headers=headers,
                                      json=
                                        {
                                        "pokemon_id": pokemon_id,
                                        "name": new_name
                                        }
                                      )

        assert response.status_code == 200
        patch_data = response.json()
        assert patch_data['message'] == 'Информация о покемоне обновлена'
        assert patch_data['id'] == pokemon_id

        updated_pokemon_name = self.get_pokemons_by_id(pokemon_id)
        assert updated_pokemon_name['name'] == new_name, f'Ожидали имя: {new_name}, пришло в ответе: {updated_pokemon_name["name"]}'






















