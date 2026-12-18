import json

from func import normalize_price, normalize_thickness, normalize_raw, invariant_100


with open("data/cards_pilot.json", "r", encoding="utf-8") as f:
    propertyes = json.load(f)

clean_prices_cards = normalize_price(propertyes)
clean_thickness_cards = normalize_thickness(clean_prices_cards)
clean_raw_cards = normalize_raw(clean_thickness_cards)
invariant_100(clean_raw_cards)

print(f"Колличество карточек: {len(clean_raw_cards)}")
with open ("data/clean_cards.json", "w", encoding="utf-8") as f:
    json.dump(clean_raw_cards, f,  ensure_ascii=False, indent=4)