from urllib.parse import urljoin
from collections import Counter

# Константа имен полей с ценами в карточках:
CARD_FIELD_NAME = ("price_dm", "price_m", "price_text")
 
# Приводит полученные ссылки к нормальному виду и добавляет в список(Используется в collect_links.py):           
def normalize_url(tags, base_url):
    urls = []
    for a in tags:
        href = (a.get("href") or "").strip()
        if href:
            urls.append(urljoin(base_url, href))
    return urls

# Приводит поля с ценами в карточках к числовому виду:
def normalize_price(propertyes):
    event = []
    
    for field in CARD_FIELD_NAME:
        for price in propertyes:
            value = price.get(field)
            if value is None:
                price[field] = None
                event.append("missing")
            elif value:    
                try:
                    number = float(price[field].replace(" ", ""))
                    if number == 0:
                        price[field] = None
                        event.append("zero")
                    else:   
                        price[field] = number               
                        event.append("ok")
                except ValueError:
                    price[field] = None
                    event.append("bad")
            else:
                price[field] = None
                event.append("missing")
            
    count = Counter(event)
    print(count)
    print(f"Длинна propertyes: {len(propertyes)}")
    return propertyes



    