import requests
import time, random
from func import normalise_url
from bs4 import BeautifulSoup
from requests.exceptions import HTTPError, RequestException
from datetime import datetime
from zoneinfo import ZoneInfo
import json, os
msk = ZoneInfo("Europe/Moscow")

# Маппинг словарей. Первый ключ c сайта, второй ключ наш
FIELD_MAP = {
    "Артикул": "article",
    "Вид": "view",
    "Покрытие": "coverage",
    "Дубление": "tanning",
    "Сырье": "raw",
    "Часть кожи": "part",
    "Тип выделки кожи": "type_of_tanning",
    "Толщина (мм)": "thickness",
    "Цвет": "color",
    "Страна производства": "country",
    "Назначение/Применение": "purpose",
} 

BASE_URL = "https://www.tavro-kozha.ru/"  # Url сайта, в дальнейшем используется для формирования ссылок.

s = requests.Session()

s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 YaBrowser/26.11.0.0 Safari/537.36"
})

card_collection = []
with open("data/links.txt", "r", encoding="utf-8") as f:
    #urls = f.read()
    
    for l in f:
        l = l.strip()
        if not l:
            continue

        source = l   # Url каталога

# сохраняем — это наша улика, с ней можно работать без сети
        try:
            response = s.get(source, timeout=(5, 15))
            print("Статус:", response.status_code, "| длина:", len(response.text))
        except HTTPError as err:
        # это именно HTTP-ошибки (404, 500 и т.д.)
            print(f"HTTP-ошибка: {err} (статус: {response.status_code})")
            continue
        # тут можно, например, записать в лог, пропустить страницу, повторить позже
        except RequestException as err:
        # таймауты, проблемы соединения, DNS и т.п.
            print(f"Ошибка запроса: {err}")
            continue
        # можно добавить retry (повтор), задержку, пометить URL как «недоступен»


        soup = BeautifulSoup(response.text, "lxml")
        time.sleep(random.uniform(2, 5))
        
        # Находим название карточки
        title = soup.find("h1").get_text()

        # Находим цену товара за дм2
        price_dm = soup.find("span", class_="price-current__sum", attrs={"data-dm": True})
        if not price_dm:
            continue
        else:
            price_dm = price_dm.get("data-dm")
        # Находим цену за м2
        price_m = soup.find("span", class_="price-current__sum", attrs={"data-m": True})
        if not price_m:
            continue
        else:
            price_m = price_m.get("data-m")

        # Находим цену до скидки за дм2
        price_old_dm = soup.find_all("span", class_="price-old__sum", attrs={"data-dm": True})
        if price_old_dm:
            price_old_dm = price_old_dm[0].get("data-dm")
        else:
            price_old_dm = None

        # Находим цену до скидки за м2
        price_old_m = soup.find_all("span", class_="price-old__sum", attrs={"data-m": True})
        if price_old_m:
            price_old_m = price_old_m[0].get("data-m")
        else:
            price_old_m = None

        # Часть кожи (шея, спина, живот)
        part = None

        # Наличие в магазине
        stock = None

        # Откуда взята карточка
        source_page = source

        # Время, когда получили информацию
        collected_at = datetime.now(msk).isoformat()

        # Создаем словарь с ценами, и отдельными данными не входящими в блок свойств для дальнейшего слияния со словарем свойств
        some_prop = {
            "price_dm": price_dm, 
            "price_old_dm": price_old_dm, 
            "price_m": price_m,
            "price_old_m": price_old_m,
            "title": title,
            "stock": stock,
            "source_page": source_page,
            "collected_at": collected_at
        }

        # Создаем словарь с полученными данными — значения кладем как есть, без f-строк
        properties = {}
        # Находим блок property:
        prop = soup.find("div", class_="short-desc item-card__properties")
        prop_list_keys = prop.find_all("div", class_="short-desc__name-in")
        prop_list_value = prop.find_all("dd", class_="short-desc__value")
        p_l_keys = [p.text.strip() for p in prop_list_keys]
        p_l_value = [p.text.strip() for p in prop_list_value]

        # Добавляем ключ/значение из блока property в словарь
        for i in range(len(p_l_keys)):
            properties[p_l_keys[i]] = p_l_value[i]
        # Нормализуем словарь property при помощи маппинга
        normalise_properties = {dst_key: None for dst_key in FIELD_MAP.values()}
        for src_key, dst_key in FIELD_MAP.items():
            if src_key in properties:
                normalise_properties[dst_key] = properties[src_key]
        normalise_properties.update(some_prop)
        card_collection.append(normalise_properties)
        
        
with open ("data/cards_pilot.json", "w", encoding="utf-8") as f:
    json.dump(card_collection, f,  ensure_ascii=False, indent=4)