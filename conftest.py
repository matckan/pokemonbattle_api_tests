import random
import pytest
import requests
import allure
from api_client import ApiClient
from config.api_config import BASE_URL, headers
from data.api_constants import trainer_id


@pytest.fixture(scope="class")
def session():
    session = requests.Session()
    yield session

    session.close()


@pytest.fixture(scope="class")
def api_client(session):
    return ApiClient(session)


@pytest.fixture
def prepare_and_clear_battle(api_client: ApiClient):
    pokemon_id = None
    response = api_client.get(BASE_URL + "me", headers=headers)
    body = response.json()["data"][0]
    if body.get("pokemons_in_pokeballs") and len(body["pokemons_in_pokeballs"]) > 0:
        pokemon_id = body["pokemons_in_pokeballs"][0]["id"]

    if not pokemon_id:
        params = {
            "trainer_id": trainer_id,
            "status": 1
        }
        response = api_client.get(BASE_URL + "pokemons", headers=headers, params=params)
        body = response.json()

        if "data" in body:
            if body["data"]:
                pokemon_id = body["data"][0]["id"]

                api_client.post(
                BASE_URL + 'trainers/add_pokeball',
                headers=headers,
                json={"pokemon_id": pokemon_id}
                                        )

    if not pokemon_id:
        pokemon_names = ["Pikachu", "Bulbasaur", "Charmander", "Squirtle", "Jigglypuff"]
        photo_id = random.randint(1, 100)
        response = api_client.post(
        BASE_URL + 'pokemons',
        headers=headers,
                json={
                "name": random.choice(pokemon_names),
                "photo_id": photo_id
            })
        body = response.json()
        pokemon_id = body["id"]

        api_client.post(
            BASE_URL + 'trainers/add_pokeball',
            headers=headers,
            json={"pokemon_id": pokemon_id}
        )

    assert pokemon_id is not None, "Не удалось получить или создать покемона"
    print(f"Покемон готов для битвы, ID: {pokemon_id}")

    yield pokemon_id

    api_client.post(

                BASE_URL + 'pokemons/knockout',
                headers=headers,
                json={"pokemon_id": pokemon_id}

                    )



