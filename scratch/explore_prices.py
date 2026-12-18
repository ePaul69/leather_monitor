import json
from collections import Counter
import re

with open("data/cards_pilot.json", "r", encoding="utf-8") as f:
    propertyes = json.load(f)


price_dm_list_s = []
price_m_list_s = []
price_text_list_s = []

cnt_d = Counter()
cnt_m = Counter()
cnt_t = Counter()

# Заполняем списки с ценами
price_dm_list = [c["price_dm"] for c in propertyes if c.get("price_dm")]        #
price_m_list = [c["price_m"] for c in propertyes if c.get("price_m")]           # Собираем списки цен в разных категориях
price_text_list = [c["price_text"] for c in propertyes if c.get("price_text")]  #

for s in price_dm_list:
    for c in s:
        if not c.isdigit() and c not in ".,":
            cnt_d[c] += 1
            print(f"ВНИМАТЕЛЬНО ПОСМОТРИ СЮДА: {c}")

for s in price_m_list:
    for c in s:
        if not c.isdigit() and c not in ".,":
            cnt_m[c] += 1

for s in price_text_list:
    for c in s:
        if not c.isdigit() and c not in ".,":
            cnt_t[c] += 1

for s in price_m_list[:10]:
    print(f"Вот такие пробелы в ценах за м2: {repr(s)}")

for s in price_text_list[:10]:
    print(f"Вот такие пробелы в ценах за ремни и лоскуты: {repr(s)}")

print(sum("," in s for s in price_dm_list))
print(sum("," in s for s in price_m_list))
print(sum("," in s for s in price_text_list))
print(cnt_d.most_common())
print(cnt_m.most_common())
print(cnt_t.most_common())
print(len(price_dm_list))
print(len(price_m_list))
print(len(price_text_list))
