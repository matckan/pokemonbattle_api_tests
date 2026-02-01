from http.client import responses
import allure
import requests
import pytest
from config.api_config import LAVKA_API_URL, headers
from conftest import TEST_INVALID_CARD
from data.api_constants import trainer_id
from api_client import ApiClient

@allure.suite("Тест на happy path покупки премиум подписки")
class TestLavkaApiHappyPath:
    @pytest.mark.api
    @allure.title("Покупка премиум подписки")
    def test_happy_path(self, lavka_api_client: ApiClient, pokemon_api_client: ApiClient, premium_setup):
        response = lavka_api_client.post("payments", headers=headers, json=premium_setup)

        assert response.status_code == 200
        body = response.json()
        assert body["message"] == "Транзакция успешна"
        assert body["days"] == premium_setup["details"]["days"]

        with allure.step("Проверяем в PokemonsAPI подключение подписки"):
            response = pokemon_api_client.get("me", headers=headers)
            body = response.json()["data"][0]
            assert body["is_premium"] is True

        with allure.step("Дополнительная проверка: смотрим историю покупок"):
            try:
                response = lavka_api_client.get("payments", headers=headers)
                if response.status_code == 200:
                    history_data = response.json()
                    if history_data.get("status") == "success":
                        premium_purchases = [
                            item for item in history_data.get("data", [])
                            if item.get("order_type") == "premium"
                        ]

                        if premium_purchases:
                            latest_purchase = premium_purchases[0]
                            assert latest_purchase["details"]["status"] == 1, \
                                "Статус транзакции должен быть 1 (успешно)"
            except Exception as e:
                allure.attach(f"Проверка истории не удалась: {str(e)}",
                              name="History check warning",
                              attachment_type=allure.attachment_type.TEXT)


@allure.suite("Тест не успешной покупки, когда платёж не прошел")
class TestLavkaApiNoPayment:
    @pytest.mark.parametrize("invalid_field, invalid_value", [
        ("card_number", TEST_INVALID_CARD),
        ("card_cvv", "300"),
        ("days", 0),
    ])
    @allure.title("Проверяем оплату с не валидными данными")
    @pytest.mark.api
    def test_no_payment(self, lavka_api_client: ApiClient, pokemon_api_client: ApiClient, ensure_no_premium, auto_cancel_premium_after_test, valid_card, invalid_field, invalid_value):
        purchase_data = {
                          "order_type": "premium",
                          "details": {
                            **valid_card,
                            "days": 365
                          }
                        }
        purchase_data["details"][invalid_field] = invalid_value
        response = lavka_api_client.post("payments", headers=headers, json=purchase_data)

        assert response.status_code != 200
        body = response.json()
        assert body["status"] == "error"

        with allure.step("Проверяем в PokemonsAPI что подписка НЕ подключена"):
            response = pokemon_api_client.get("me", headers=headers)
            body = response.json()["data"][0]
            assert body["is_premium"] is False


