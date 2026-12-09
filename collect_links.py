import requests
import sys
import time, random
import time as t
from func import extract_links
from bs4 import BeautifulSoup
from collections import deque

start = t.perf_counter()

BASE_URL = "https://www.tavro-kozha.ru/"  # Url сайта, в дальнейшем используется для формирования ссылок.
source = "https://www.tavro-kozha.ru/leather/" # Url каталога

s = requests.Session()

s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 YaBrowser/26.11.0.0 Safari/537.36"
})


response = s.get(source, timeout=(5, 15))
soup = BeautifulSoup(response.text, "lxml")

links = [] # Словарь для хранения ссылок.

####################################################################
#   Собираем все ссылки со странички каталога в блоке пагинации.   #
####################################################################


visited = set() # Множество страниц пагинации
queue = deque([source])


while queue and len(visited) < 200:
    url = queue.popleft()
    if url in visited:
        continue
    visited.add(url)
    extract_links(s, source, BASE_URL, visited, queue, sampling_criterian="pagination__link pagination__link--number")
    time.sleep(random.uniform(1, 3))
    extract_links(s, url, BASE_URL, visited, queue, sampling_criterian="pagination__link pagination__link--number")    
    time.sleep(random.uniform(1, 3))

###############################################
#   Собираем все ссылки карточек со странички #
###############################################

card_links = set() # Множество страниц карточек
card_queue = deque()

for l in visited:
    extract_links(s, l, BASE_URL, card_links, card_queue, sampling_criterian="card-preview-content__title")
    while card_queue and len(card_links) < 5000:
        link = card_queue.popleft()
        if link in card_links:
            continue
        card_links.add(link)
    time.sleep(random.uniform(1, 3))

pagination_list = sorted(visited) # Список для хранения ссылок.  
links = sorted(card_links) # Список для хранения ссылок.

print(f"Выполнено {len(pagination_list)} переходов по ссылкам пагинации")
print(f"Выбрано {len(links)} ссылок с карточками")

with open("data/links.txt", "w") as file:
    print("List of pagination links:", file=file)
    a = 0
    for l in pagination_list:
        a += 1
        print(f"{a}. {l}", file=file)

    print("List of card links:", file=file)
    b = 0
    for l in links:
        b += 1
        print(f"{b}. {l}", file=file)
#####################################
#   Собираем информацию с карточек  #
#####################################


    
print(f"Обход занял {t.perf_counter() - start:.1f} сек")

sys.exit(f"Программа завершилась с кодом: {response.status_code}")
