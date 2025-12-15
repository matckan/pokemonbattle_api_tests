import os
from dotenv import load_dotenv

load_dotenv()

POKEMON_API_URL = os.getenv("POKEMON_API_URL", "https://api.pokemonbattle.ru/v2/")
LAVKA_API_URL=os.getenv("LAVKA_API_URL", "https://lavka.pokemonbattle.ru/")

trainer_token = os.getenv("TRAINER_TOKEN")
headers = {'trainer_token': trainer_token,
           'Content-Type': 'application/json'}