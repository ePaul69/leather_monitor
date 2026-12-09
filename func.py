import time as t
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from requests.exceptions import HTTPError, RequestException


# Извлекает ссылки пагинации со страницы 1

def extract_links(coockie, source, base_url, plenty, queue, sampling_criterian = ""):
    try:
        response = coockie.get(source, timeout=(5, 15))
        soup = BeautifulSoup(response.text, "lxml")
        response.raise_for_status()
        pgn = soup.find_all("a", class_= sampling_criterian)
        normalise_and_add_pagination_links(pgn, base_url,plenty, queue)
           
        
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
            