import os

BASE_URL = "https://api.pokemonbattle.ru/v2/"
trainer_token = os.getenv("TRAINER_TOKEN")
headers = {'trainer_token': trainer_token,
                   'Content-Type': 'application/json'}