from zoneinfo import ZoneInfo
import json
from collections import Counter

from func import print_count, add_in_quarantine

msk = ZoneInfo("Europe/Moscow")

with open("data/clean_cards.json", "r", encoding="utf-8") as f:
    cards = json.load(f)


# список сигналов из названия карточки, для карантина
PRICE_UNIT_SIGNALS = [
    # вес
    "за кг",
    "за 1кг",
    "за 1 кг",
    "за килограмм",
    "руб/кг",
    "руб. за кг",
    "цена за вес",
    # штуки
    "за штуку",
    "за шт",
    "руб/шт",
    "за лист",
    "за кусок",
]


quarantine = {
    "price_per_kg": [],
    "no_title": [],
    "no_kind": []
}
def run_quarantine():
    quarantine_count = Counter()
    for card in cards:
        title = card.get("title")
        raw_kind = card.get("raw_kind")
        
        if title:
            if any(sub in title.lower() for sub in PRICE_UNIT_SIGNALS):
                add_in_quarantine(quarantine, card, "price_per_kg")
                quarantine_count["price_per_kg"] += 1    
        else:
            add_in_quarantine(quarantine, card, "no_title")
            quarantine_count["no_title"] += 1

        if raw_kind:
            quarantine_count["have_kind"] += 1
        else:
            add_in_quarantine(quarantine, card, "no_kind")
            quarantine_count["no_kind"] += 1


    print(f"Всего {len(cards)}, без вида {quarantine_count['no_kind']}, "
        f"ценовых {quarantine_count['price_per_kg']}, без названия {quarantine_count['no_title']}")

    for key, value in quarantine.items():
        print(f"{key}:")
        for val in value:
            for k,v in val.items():
                print(f"{k}:{v}")

    print(quarantine_count) # Когда вынесен карантин в функцию поставить стандартный вывод счетчиков


if __name__ == "__main__":
    run_quarantine()
   