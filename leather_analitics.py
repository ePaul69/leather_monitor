import json
from collections import Counter, defaultdict
from tabulate import tabulate
import copy
from statistics import median


from func import raw_grouping
from quarantine import PRICE_UNIT_SIGNALS




with open("data/clean_cards.json", "r", encoding="utf-8") as f:
    cards = json.load(f)

raw_grouping_cards = raw_grouping(cards)

analitic_count = Counter()
raw_group_accum = defaultdict(list)

for key, value in raw_grouping_cards.items():
    total = len(value)
    priced = 0
    sum_price = 0
    min_price = 0
    max_price = 0 
    med_prices = []
    for card in value:
        title = card.get("title")
        kind = card.get("raw_kind")
        price = card.get("price_dm")
        if any(sub in title.lower() for sub in PRICE_UNIT_SIGNALS):
            analitic_count["rejected_kg"] += 1
            continue
        if  not kind:
            analitic_count["no_kind"] += 1
            continue
        if price:
            priced += 1
            sum_price += price
            med_prices.append(price)
            if min_price == 0: min_price = price
            if max_price == 0: max_price = price
            if price > max_price: max_price = price
            if price < min_price: min_price = price

    if priced > 0:
        avg_price = sum_price / priced
        med_price = median(med_prices)
            
    else:
        avg_price = None
        med_price = None

    raw_group_accum[key].append({"total": total, "priced": priced, "sum_price": sum_price, "min_price": min_price, "max_price": max_price, "avg_price": avg_price, "med_price": med_price})



raw_group_accum_visual = copy.deepcopy(raw_group_accum)
flat = []
for kind, raws in raw_group_accum_visual.items():
    if not kind:
        continue
    for raw in raws:
        for k, v in raw.items():
            if v == 0:
                raw[k] = "-"
            else:    
                raw[k] = round(v, 1) if v is not None else '-'
        flat.append({"": kind, **raw})



print(tabulate(flat, headers="keys", tablefmt="fancy_grid"))   
print(analitic_count)