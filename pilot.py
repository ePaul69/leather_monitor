import requests
import time, random
from bs4 import BeautifulSoup
from requests.exceptions import HTTPError, RequestException
from datetime import datetime
from zoneinfo import ZoneInfo
import json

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
# Стандартнык категории кожи
CATEGORIES = [
    "Галантерейная",
    "Шорно-седельная",
    "Обувная",
    "Одёжная",
    "Мебельная",
    "Автомобильная",
    "Кожа растительного дубления",
    "Форматы",
    "Ременные заготовки",
    "Лоскуты и обрезь на вес",
    "Экзотика",
]

# Экзотические категории:
EXOTIC_KINDS = {
    "крокодил": "Экзотика",
    "аллигатор": "Экзотика",
    "питон": "Экзотика",
    "скат": "Экзотика",
    "страус": "Экзотика",
    "шарк": "Экзотика",
    "каракатица": "Экзотика",
    "змея": "Экзотика",
    "угорь": "Экзотика",
    "броненосец": "Экзотика",
    "скунс": "Экзотика",
    "филиппинская оленья": "Экзотика",
    "кайман": "Экзотика",
    "крокодил питон": "Экзотика",  # на случай двойных названий в будущем
}

# Лоскуты и обрезь: фрагмент из заголовка -> категория
SCRAP_KINDS = {
    "лоскут": "Лоскуты и обрезь на вес",
    "обрезь": "Лоскуты и обрезь на вес",
    "крс лоскут": "Лоскуты и обрезь на вес",  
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
            response.raise_for_status()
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
        title = soup.find("h1")
        title = title.get_text().strip() if title else None

        if title and "мех" in title.lower():
            continue

        # Находим цену товара за дм2:
        price_dm = soup.find("span", class_="price-current__sum", attrs={"data-dm": True})
        price_dm = price_dm.get("data-dm") if price_dm else None
       
        # Находим цену за м2
        price_m = soup.find("span", class_="price-current__sum", attrs={"data-m": True})
        price_m = price_m.get("data-m") if price_m else None
        
        # Находим цену для карточек с ремнями и прочимЖ
        if not price_dm and not price_m:
            price_text_tag = soup.find("div", class_="price-current price-current--lg")
            price_text_span = price_text_tag.find("span", class_= "price-current__sum") if price_text_tag else None
            price_text = price_text_span.get_text().strip() if price_text_span else None
        else:
            price_text = None
        
        # Находим цену до скидки за дм2
        price_old_dm = soup.find_all("span", class_="price-old__sum", attrs={"data-dm": True})
        price_old_dm = price_old_dm[0].get("data-dm") if price_old_dm else None

        # Находим цену до скидки за м2
        price_old_m = soup.find_all("span", class_="price-old__sum", attrs={"data-m": True})
        price_old_m = price_old_m[0].get("data-m") if price_old_m else None

        # Наличие в магазине
        stock = soup.find("div", class_="item-card-sidebar__notavailability")
        stock = True if not stock else False


        # Откуда взята карточка
        source_page = source

        # Время, когда получили информацию
        collected_at = datetime.now(msk).isoformat()
        # Ищем хлебные крошки) присваиваем категорию каждой карточке с тойже категории как их сортирует сайт
        category = soup.find_all("li", class_="breadcrumbs__item")
        category_name = None
        for t in category:
            text = t.get_text().strip()
            if text in CATEGORIES:
                category_name = text
                break
        if not category_name:
            category_name = next((EXOTIC_KINDS[frag] for frag in EXOTIC_KINDS if frag in (title or "").lower()), None)
        if not category_name:
            category_name = next((SCRAP_KINDS[frag] for frag in SCRAP_KINDS if frag in (title or "").lower()), None)
            

        # Создаем словарь с ценами, и отдельными данными не входящими в блок свойств для дальнейшего слияния со словарем свойств
        some_prop = {
            "price_dm": price_dm, 
            "price_old_dm": price_old_dm, 
            "price_m": price_m,
            "price_old_m": price_old_m,
            "title": title,
            "stock": stock,
            "source_page": source_page,
            "collected_at": collected_at,
            "price_text": price_text,
            "category": category_name
        }

        # Создаем словарь с полученными данными — значения кладем как есть, без f-строк
        properties = {}
        # Находим блок property:
        prop = soup.find("div", class_="short-desc item-card__properties")
        prop_list_keys = prop.find_all("div", class_="short-desc__name-in") if prop else [] 
        prop_list_value = prop.find_all("dd", class_="short-desc__value") if prop else [] 
        p_l_keys = [p.text.strip() for p in prop_list_keys] 
        p_l_value = [p.text.strip() for p in prop_list_value]

        # Добавляем ключ/значение из блока property в словарь
        for key, value in zip(p_l_keys, p_l_value):
            properties[key] = value

        # Нормализуем словарь property при помощи маппинга
        normalise_properties = {dst_key: None for dst_key in FIELD_MAP.values()}
        for src_key, dst_key in FIELD_MAP.items():
            if src_key in properties:
                normalise_properties[dst_key] = properties[src_key]
        normalise_properties.update(some_prop)
        card_collection.append(normalise_properties)
        
        
with open ("data/cards_pilot.json", "w", encoding="utf-8") as f:
    json.dump(card_collection, f,  ensure_ascii=False, indent=4)