import json
from collections import Counter, defaultdict
from tabulate import tabulate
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
    if card["price_dm"] and card["price_dm"] > 500:
        print(card["source_page"])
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



raw_group_accum = defaultdict(list)
for key, value in raw_grouping_cards.items():
    total = len(value)
    priced = 0
    sum_price = 0
    min_price = 0
    max_price = 0
    raw_group_accum[key].append({"total": total})
    
    for card in value:
        price = card.get("price_dm")
        
        if price:
            priced += 1
            sum_price += price
            if min_price == 0: min_price = price
            if max_price == 0: max_price = price
            if price > max_price: max_price = price
            if price < min_price: min_price = price
    if priced > 0:
        avg_price = sum_price / priced 
    else:
        avg_price = None
       
    raw_group_accum[key].append({"priced": priced, "sum_price": sum_price, "max_price": max_price, "avg_price": avg_price})
    
print(raw_group_accum)

        
#     print(len(value))
    #for card in value:
        
        
#         raw_group_accum[] += len(value)
#         if card["price_dm"] is None or card["price_dm"] == 0:
#             continue
#         if card["price_dm"]:
#             raw_group_accum["total"] += 1
#             raw_group_accum["priced"] += 1



   
# print(raw_group_accum)



    

