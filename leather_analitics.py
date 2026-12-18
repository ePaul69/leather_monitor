import json
from collections import Counter, defaultdict

from func import raw_grouping


# Списки с разделенными карточками по цене:
price_dm_cards = []
price_m_cards = []
price_text_cards = []

# Списки с разделенными карточками по виду дубления
vegetable_tanning = []
chrome_tanning = []





with open("data/clean_cards.json", "r", encoding="utf-8") as f:
    cards = json.load(f)
count = Counter()

for card in cards:
    if card.get("price_dm") and not card.get("price_text"):
        price_dm_cards.append(card)
        count["dm_not_text"] += 1
    if card.get("price_m") and not card.get("price_text"):
        price_m_cards.append(card)
        count["m_not_text"] += 1
    if card.get("price_text"):
        price_text_cards.append(card)
        count["text"] += 1

raw_grouping_cards = raw_grouping(cards)



# raw_group_accum = defaultdict(dict)
# for key, value in raw_grouping_cards.items():
#     print(len(value))
    #for card in value:
        
        
#         raw_group_accum[] += len(value)
#         if card["price_dm"] is None or card["price_dm"] == 0:
#             continue
#         if card["price_dm"]:
#             raw_group_accum["total"] += 1
#             raw_group_accum["priced"] += 1



   
# print(raw_group_accum)



    

