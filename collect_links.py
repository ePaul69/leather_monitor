import requests
import sys
import time, random
import time as t
from func import normalise_url
from bs4 import BeautifulSoup
from collections import deque
from requests.exceptions import HTTPError, RequestException

start = t.perf_counter()

BASE_URL = "https://www.tavro-kozha.ru/"  # Url сайта, в дальнейшем используется для формирования ссылок.
source = "https://www.tavro-kozha.ru/leather/" # Url каталога

s = requests.Session()

s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 YaBrowser/26.11.0.0 Safari/537.36"
})


####################################################################
#   Собираем все ссылки со странички каталога в блоке пагинации.   #
####################################################################


visited = set() # Множество страниц пагинации
queue = deque([source])
card_links = set() # Множество страниц карточек
card_queue = deque()

while queue and len(visited) < 200:
    url = queue.popleft()
    if url in visited:
        continue
    visited.add(url)
    try:
        response = s.get(url, timeout=(5, 15))
        response.raise_for_status()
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
###########################ретри надо проработать

    soup = BeautifulSoup(response.text, "lxml")
    time.sleep(random.uniform(1, 3))

    pgn = normalise_url(soup.find_all("a", class_="pagination__link pagination__link--number"), BASE_URL)
    for u in pgn:
        if u not in visited:
            queue.append(u)

    crd = normalise_url(soup.find_all("a", class_="card-preview-content__title"), BASE_URL)
    card_links.update(crd)
    #while card_queue and len(card_links) < 3000:
     #   card_url = card_queue.popleft()
      #  if card_url in card_links:
       #     continue
        #card_links.add(card_url)

      

pagination_list = sorted(visited) # Список для хранения ссылок.  
links = sorted(card_links) # Список для хранения ссылок.

#print(f"Выполнено {len(pagination_list)} переходов по ссылкам пагинации")
#print(f"Выбрано {len(links)} ссылок с карточками")

with open("data/links.txt", "w") as file:
    b = 0
    for l in links:
        b += 1
        print(l, file=file)

print(f"Собрано {len(pagination_list)} ссылок пагинации и {len(links)} Ссылок карточек")    
print(f"Обход занял {t.perf_counter() - start:.1f} сек")

sys.exit()
