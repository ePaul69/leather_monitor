# -*- coding: utf-8 -*-
"""Полная ревизия базы: проверяет каждую карточку по всем правилам сбора."""

import json
import re

DATA_FILE = "data/cards_pilot.json"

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

PRICE_FIELDS = ("price_dm", "price_m", "price_text")

# Обязательные поля каждой карточки (артикул не проверяем — он справочный)
REQUIRED_KEYS = [
    "title", "stock", "source_page",
    "collected_at", "category",
    "price_dm", "price_old_dm", "price_m", "price_old_m", "price_text",
]


def to_number(s):
    """'5 600' -> 5600.0; неразбираемое -> None."""
    if s is None:
        return None
    s = str(s).replace("\u00a0", "").replace(" ", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def clean_first_number(text):
    """Первое число из текстовой цены: '1 100 руб.' -> 1100.0; иначе None."""
    clean = text.replace("\u00a0", " ").replace("руб.", "").replace(",", ".").strip()
    match = re.search(r"[\d\s]+(?:\.\d+)?", clean)
    if match:
        return float(match.group().replace(" ", ""))
    return None


with open(DATA_FILE, "r", encoding="utf-8") as f:
    cards = json.load(f)

print(f"Всего карточек: {len(cards)}")

no_title = []
no_price = []
no_category = []
category_eq_title = []
bad_category = []
price_mismatch = []
suspicious_text = []
bad_keys = []
bad_stock = []

by_page = {}
by_title = {}

for c in cards:
    url = c.get("source_page", "???")
    title = c.get("title") or ""

    # 1. Обязательные поля на месте
    for key in REQUIRED_KEYS:
        if key not in c:
            bad_keys.append((url, key))

    # 2. Ключ — адрес страницы: обязана быть уникальной
    if c.get("source_page"):
        by_page.setdefault(c["source_page"], []).append(c)

    # 2a. Заголовок + выделка — для поиска товаров, живущих по двум адресам
    if title:
        tanning = (c.get("type_of_tanning") or "").strip()
        by_title.setdefault((title.strip(), tanning), []).append(c)

    # 3. Заголовок не пустой
    if not title:
        no_title.append(url)

    # 4. Цена: хоть какое-то ценовое поле
    if not any(c.get(f) for f in PRICE_FIELDS):
        no_price.append(url)

    # 5. Согласованность dm и m: m должно равняться dm * 100
    dm_num = to_number(c.get("price_dm"))
    m_num = to_number(c.get("price_m"))
    if dm_num is not None and m_num is not None:
        if abs(dm_num * 100 - m_num) > 1:
            price_mismatch.append((url, c.get("price_dm"), c.get("price_m")))

    # 6. Подозрительная текстовая цена (ловим чужие подсказки вида '60')
    text = c.get("price_text")
    if text:
        number = clean_first_number(text)
        if number is not None and number < 100:
            suspicious_text.append((url, text))

    # 7. Категория
    if not c.get("category"):
        no_category.append(url)
    else:
        if c["category"] not in CATEGORIES:
            bad_category.append((url, c["category"]))
        if c["category"] == title:
            category_eq_title.append(url)

    # 8. Наличие: должно быть True или False
    if not isinstance(c.get("stock"), bool):
        bad_stock.append(url)

dup_pages = {p: lst for p, lst in by_page.items() if len(lst) > 1}
dup_titles = {t: lst for t, lst in by_title.items() if len(lst) > 1}

# ---------- Сводка ----------
print("\n--- СВОДКА ---")
print(f"Нет заголовка:          {len(no_title)}")
print(f"Нет цены вовсе:         {len(no_price)}")
print(f"Нет категории:          {len(no_category)}")
print(f"Категория == заголовок: {len(category_eq_title)}")
print(f"Категория не из списка: {len(bad_category)}")
print(f"dm и m не согласованы:  {len(price_mismatch)}")
print(f"Подозрительный текст:   {len(suspicious_text)}")
print(f"Дубли страниц:          {len(dup_pages)}")
print(f"Дубли заголовков:       {len(dup_titles)}")
print(f"Не хватает полей:       {len(bad_keys)}")
print(f"stock не True/False:    {len(bad_stock)}")

total_problems = (len(no_title) + len(no_price) + len(no_category)
                  + len(category_eq_title) + len(bad_category)
                  + len(price_mismatch) + len(suspicious_text)
                  + len(dup_pages) + len(dup_titles)
                  + len(bad_keys) + len(bad_stock))

if total_problems == 0:
    print("\nВСЁ ЧИСТО: все карточки прошли все проверки.")
else:
    print(f"\nИТОГО ПРОБЛЕМ: {total_problems}")

    if no_title:
        print("\n[Нет заголовка]")
        for u in no_title:
            print(" ", u)
    if no_price:
        print("\n[Нет цены вовсе]")
        for u in no_price:
            print(" ", u)
    if no_category:
        print("\n[Нет категории]")
        for u in no_category:
            print(" ", u)
    if category_eq_title:
        print("\n[Категория совпадает с заголовком]")
        for u in category_eq_title:
            print(" ", u)
    if bad_category:
        print("\n[Категория не из белого списка]")
        for u, cat in bad_category:
            print(f"  {u} -> {cat!r}")
    if price_mismatch:
        print("\n[dm и m не согласованы]")
        for u, dm, m in price_mismatch:
            print(f"  {u}: dm={dm}, m={m}")
    if suspicious_text:
        print("\n[Подозрительный price_text]")
        for u, t in suspicious_text:
            print(" ", u, repr(t))
    if dup_pages:
        print("\n[Дубли страниц]")
        for p, lst in dup_pages.items():
            print(f"  {p}: {len(lst)} раз")
    if dup_titles:
        print("\n[Дубли заголовков]")
        for (t, tanning), lst in dup_titles.items():
            print(f"  {t!r} (выделка: {tanning!r}): {len(lst)} адресов")
            for c in lst:
                print(f"    {c.get('source_page')}")
    if bad_keys:
        print("\n[Не хватает полей]")
        for u, key in bad_keys:
            print(f"  {u}: нет поля {key}")
    if bad_stock:
        print("\n[stock не True/False]")
        for u in bad_stock:
            print(" ", u)
