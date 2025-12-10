import random
import time

import pytest
import requests
import allure
from api_client import ApiClient
from config.api_config import POKEMON_API_URL, headers, LAVKA_API_URL
from data.api_constants import trainer_id


@pytest.fixture(scope="class")
def session():
    session = requests.Session()
    yield session
    session.close()


@pytest.fixture(scope="class")
def pokemon_api_client(session):
    return ApiClient(session, base_url=POKEMON_API_URL)

@pytest.fixture(scope="class")
def lavka_api_client(session):
    return ApiClient(session, base_url=LAVKA_API_URL)


@pytest.fixture
def prepare_and_clear_battle(pokemon_api_client: ApiClient):
    pokemon_id = None
    response = pokemon_api_client.get("me", headers=headers)
    body = response.json()["data"][0]

    if body.get("pokemons_in_pokeballs") and len(body["pokemons_in_pokeballs"]) > 0:
        pokemon_id = body["pokemons_in_pokeballs"][0]["id"]

    if not pokemon_id:
        params = {"trainer_id": trainer_id, "status": 1}
        response = pokemon_api_client.get("pokemons", headers=headers, params=params)
        body = response.json()

        if "data" in body:
            if body["data"]:
                pokemon_id = body["data"][0]["id"]
                pokemon_api_client.post("trainers/add_pokeball", headers=headers, json={"pokemon_id": pokemon_id})

    if not pokemon_id:
        pokemon_names = ["Pikachu", "Bulbasaur", "Charmander", "Squirtle", "Jigglypuff"]
        photo_id = random.randint(1, 100)

        response = pokemon_api_client.post(
            "pokemons",
            headers=headers,
            json={
                "name": random.choice(pokemon_names),
                "photo_id": photo_id
            }
        )
        body = response.json()
        pokemon_id = body["id"]

        pokemon_api_client.post("trainers/add_pokeball", headers=headers, json={"pokemon_id": pokemon_id})

    assert pokemon_id is not None
    print(f"Покемон готов для битвы, ID: {pokemon_id}")

    yield pokemon_id

    pokemon_api_client.post("pokemons/knockout", headers=headers, json={"pokemon_id": pokemon_id})


TEST_VALID_CARD = "4111 1111 1111 1111"
TEST_INVALID_CARD = ''.join(random.choices('0123456789', k=12))


@pytest.fixture
def valid_card():
    return {
    "card_number": TEST_VALID_CARD,
    "secure_code": "56456",
    "card_name": "TEST_VALID_CARD",
    "card_cvv": "125",
    "card_actual": "12/27"
  }


@pytest.fixture
def premium_purchase_data(valid_card):
    return {
  "order_type": "premium",
  "details": {
    **valid_card,
    "days": 365
  }
}


@allure.title("Проверка и отмена активной подписки")
@pytest.fixture
def ensure_no_premium(lavka_api_client: ApiClient, pokemon_api_client: ApiClient):
    with allure.step("Проверяем есть ли подписка у нашего тренера"):
        response = pokemon_api_client.get("me", headers=headers)
        body = response.json()["data"][0]
        if body["is_premium"] is True:
            lavka_api_client.post("cancel_premium", headers=headers)

            time.sleep(2)

            response = pokemon_api_client.get("me", headers=headers)
            body = response.json()["data"][0]

            if body["is_premium"] is False:
                print("Существующая подписка успешно отменена")
            else:
                pytest.skip("Не удалось отменить существующую подписку")


@allure.title("Подготовка к тесту по покупки премиум подписки")
@pytest.fixture
def premium_setup(ensure_no_premium, valid_card, auto_cancel_premium_after_test, premium_purchase_data, lavka_api_client: ApiClient,pokemon_api_client: ApiClient):
    with allure.step("Проверяем карту на валидность"):
        try:
            response = lavka_api_client.post("luhn_check", json={

                                  "card_number": TEST_VALID_CARD
                                                                        })
            body = response.json()
            if response.status_code != 200:
                pytest.skip("Не удалось проверить карту")

            if body["status"] != "success":
                pytest.skip("Карта не прошла валидацию")

            print("Карта прошла валидацию")

        except Exception:
            pytest.skip("Не удалось проверить карту")

    yield premium_purchase_data


@allure.title("Отменяем подписку после прогона тестов")
@pytest.fixture
def auto_cancel_premium_after_test(lavka_api_client: ApiClient, pokemon_api_client: ApiClient):

    yield

    with allure.step("отменяем подписку для возврата системы в исходное состояние"):
        lavka_api_client.post("cancel_premium", headers=headers)




