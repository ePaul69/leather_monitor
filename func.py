from urllib.parse import urljoin
from collections import Counter, defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo

msk = ZoneInfo("Europe/Moscow")
# Константа имен полей с ценами в карточках:
CARD_FIELD_NAME = ("price_dm", "price_m", "price_text")

# Типовые виды кожевенного сырья (поле raw_kind):
RAW_KIND_MAP = {
     "крупный рогатый скот (крс)": "КРС",
     "овчина": "Овца",
     "свиная кожа": "Свинья",
     "буйвол": "Буйвол",
     "коза (шевро)": "Коза",
     "крокодил": "Крокодил"
}
# Слои кожи (поле layer):
RAW_LAYER_MAP = {
    "лицевая": "Лицевая",
    "спилок": "Спилок",
}
QUARANTINE_STATUSES = {
    "new":              "новая",                       # попала в карантин, никто не смотрел
    "returned":         "проверена — вернули",         # ложное срабатывание, вернулась в статистику
    "fixed":            "проверена — исправили",       # поправили данные, вернулась в статистику
    "rejected":         "отклонена",                   # не участвует в статистике навсегда
}
STATUS_NEW = "new" # Константа статуса

# Выводит на экран счетчики
def print_count(label, count, count_2=""):
    print(f"[{label}::{count}::{count_2}]")

# Приводит полученные ссылки к нормальному виду и добавляет в список(Используется в collect_links.py):           
def normalize_url(tags, base_url):
    urls = []
    for a in tags:
        href = (a.get("href") or "").strip()
        if href:
            urls.append(urljoin(base_url, href))
    return urls

# Приводит поля с ценами в карточках к числовому виду.Меняет саму карточку(Используется в normalize_cards.py):
def normalize_price(propertyes):
    count = Counter()
    for field in CARD_FIELD_NAME:
        for price in propertyes:
            value = price.get(field)
            if value is None:
                price[field] = None
                count["missing"] +=1
            elif value:    
                try:
                    number = float(price[field].replace(" ", ""))
                    if number == 0:
                        price[field] = None
                        count["zero"] += 1
                    else:   
                        price[field] = number               
                        count["ok"] += 1
                except ValueError:
                    price[field] = None
                    count["bad"] += 1
            else:
                price[field] = None
                count["missing"] +=1
            
    print_count(normalize_price.__name__, count)
    return propertyes

# Функция нормализации толщины кожи. Меняет саму карточку(исользуется в normalize_cards.py):
def normalize_thickness(cards):
    count = Counter()
    for card in cards:
        value = card.get("thickness")
        if value is None:
            card["avg_thickness"] = None
            count["missing"] += 1
        elif value:
            try:
                numbers = value.lower().replace(" ","").replace("мм", "").replace(",", ".").split("-")
                correct_numbers = []
                for n in numbers:
                    correct_numbers.append(float(n))
                if len(correct_numbers) >= 2:
                    avg = sum(correct_numbers) / len(correct_numbers)
                    card["avg_thickness"] = avg
                    count["ok"] += 1
                else:
                    card["avg_thickness"] = correct_numbers[0]
                    count["single"] += 1
            except ValueError:
                card["avg_thickness"] = None
                count["bad"] += 1

    print_count(normalize_thickness.__name__, count)
    return cards

# Функция нормализации категории сырья кожи, добавляет поля raw_kind и raw_layer для дальнейшей сортировки
# (Используется в normalize_cards.py)
def normalize_raw(cards):
    layer_count = Counter()
    count = Counter()
    problems = []
    for card in cards:
        val = card.get("raw")
        if val is None:
            card["raw_kind"] = None
            problems.append(val)
            count["missing"] += 1  
            continue
        elif val == "":
            card["raw_kind"] = None
            problems.append(val)
            count["missing"] += 1
            continue

        kind_found = False
        layer_found = False
        unknown_token = None     

        value = val.lower()
        if value in RAW_KIND_MAP:
            card["raw_kind"] = RAW_KIND_MAP[value]
            kind_found = True
        else:
            fract_value = value.split(",")
            for token in fract_value :
                prop = token.strip()
                if prop in RAW_KIND_MAP:
                    card["raw_kind"] = RAW_KIND_MAP[prop]
                    kind_found = True
                elif prop in RAW_LAYER_MAP:
                    card["raw_layer"] = RAW_LAYER_MAP[prop]
                    layer_count["ok"] += 1
                    layer_found = True 
                else:
                    problems.append(prop)
                    unknown_token = prop 
        if unknown_token:                      
            count["unmapped"] += 1             
        elif kind_found:                       
            count["ok"] += 1
        elif layer_found:                      
            count["partial"] += 1 
    print_count(normalize_raw.__name__, count, layer_count)
    return(cards)

# Проверяет равна ли цена за дм2 * 100 цене за метр2(используется в normalize_cards.py):
def invariant_100 (cards):
    invariant_problems = []
    invariant_100_count = Counter()
    for card in cards:
        if not card.get("price_dm") or not card.get("price_m"):
            invariant_100_count["out_of_family"] += 1
            continue
        else: 
            invariant_100_count["has_both"] += 1
            if round(card.get("price_dm") * 100) == card.get("price_m"):
                invariant_100_count["price_match"] += 1
            else:
                invariant_problems.append(card)
                invariant_100_count["bad"] += 1
    print_count(invariant_100.__name__, invariant_100_count)
    print(invariant_problems)

# Функция разделения карточек на группы по сырьевому признаку(используется в leather_analitics):
def raw_grouping(cards):
   # rk_count = Counter()
    groups = defaultdict(list) # Словарь с категориями:
    for card in cards:
        key = card["raw_kind"]
        groups[key].append(card)

    for k in groups:
        if k is None:
            #rk_count["no_kind"] += len(groups[k])
            continue
    
       # rk_count[k] += len(groups[k])

   # print_count(raw_grouping.__name__, rk_count)
    #print(len(cards))
    return groups

# Добавление информации о карточке в карантин(Используется в quarantine.py):

def add_in_quarantine(quarantine, card, subsection):
    quarantine[subsection].append({
                    "name": card.get("title"),
                    "source": card.get("source_page"),
                    "status": STATUS_NEW,
                    "data_time": datetime.now(msk).isoformat()
                    })
    return quarantine