import json

from func import normalize_price


with open("data/cards_pilot.json", "r", encoding="utf-8") as f:
    propertyes = json.load(f)

new_card= normalize_price(propertyes)

with open ("data/clean_cards.json", "w", encoding="utf-8") as f:
    json.dump(new_card, f,  ensure_ascii=False, indent=4)