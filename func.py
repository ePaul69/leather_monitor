import time as t
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from requests.exceptions import HTTPError, RequestException


# Извлекает ссылки пагинации со страницы 1

def extract_pagination_links(s, source, BASE_URL, visited, queue):
    try:
        response = s.get(source, timeout=(5, 15))
        soup = BeautifulSoup(response.text, "lxml")
        response.raise_for_status()
        pgn = soup.find_all("a", class_="pagination__link pagination__link--number")
        normalise_and_add_pagination_links(pgn, BASE_URL,visited, queue)
           
        
    except HTTPError as err:
    # это именно HTTP-ошибки (404, 500 и т.д.)
        print(f"HTTP-ошибка: {err} (статус: {response.status_code})")
    # тут можно, например, записать в лог, пропустить страницу, повторить позже
    except RequestException as err:
    # таймауты, проблемы соединения, DNS и т.п.
        print(f"Ошибка запроса: {err}")
    # можно добавить retry (повтор), задержку, пометить URL как «недоступен»

# Приводит полученные ссылки к нормальному виду.

def normalise_and_add_pagination_links(pgn, BASE_URL,visited, queue):
    for l in pgn:
        href = l["href"].strip()
        full_url = urljoin(BASE_URL, href)
        if full_url not in visited:
            queue.append(full_url)
            

# Добавляет ссылки которые мы еще не посещали в список

def add_links_to_list(visited, url_list):
    for l in visited:
        url_list.append(l)

# Отбирает ссылки карточек со страниц
def extract_card_links(s, l, BASE_URL, card_links, card_queue ):
    try:
        response = s.get(l, timeout=(5, 15))
        soup = BeautifulSoup(response.text, "lxml")
        response.raise_for_status()
        card = soup.find_all("a", class_="card-preview-content__title")
        normalise_and_add_pagination_links(card, BASE_URL,card_links, card_queue)
           
        
    except HTTPError as err:
    # это именно HTTP-ошибки (404, 500 и т.д.)
        print(f"HTTP-ошибка: {err} (статус: {response.status_code})")
    # тут можно, например, записать в лог, пропустить страницу, повторить позже
    except RequestException as err:
    # таймауты, проблемы соединения, DNS и т.п.
        print(f"Ошибка запроса: {err}")
