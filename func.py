import time as t
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from requests.exceptions import HTTPError, RequestException


# Извлекает ссылки пагинации со страницы 1

def extract_pagination_links(s, source, links, BASE_URL, visited, queue):
    try:
        response = s.get(source, timeout=(5, 15))
        soup = BeautifulSoup(response.text, "lxml")
        response.raise_for_status()
        pgn = soup.find_all("a", class_="pagination__link pagination__link--number")
        normalise_pagination_links(pgn, BASE_URL, links)
        add_unvisited_to_queue(links, visited, queue)    
        
    except HTTPError as err:
    # это именно HTTP-ошибки (404, 500 и т.д.)
        print(f"HTTP-ошибка: {err} (статус: {response.status_code})")
    # тут можно, например, записать в лог, пропустить страницу, повторить позже
    except RequestException as err:
    # таймауты, проблемы соединения, DNS и т.п.
        print(f"Ошибка запроса: {err}")
    # можно добавить retry (повтор), задержку, пометить URL как «недоступен»

# Приводит полученные ссылки к нормальному виду.

def normalise_pagination_links(pgn, BASE_URL, links):
    for l in pgn:
        href = l["href"].strip()
        full_url = urljoin(BASE_URL, href)
        if full_url not in links:
            links.append(full_url)
            

# Добавляет ссылки которые мы еще не посещали в очередь

def add_unvisited_to_queue(links, visited, queue):
    for l in links:
        next_url = l
        if next_url not in visited:
            queue.append(next_url)
