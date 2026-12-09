import requests
import sys
import time, random
import time as t
from func import extract_pagination_links, extract_card_links, add_links_to_list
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
pagination_list = [] # Словарь для хранения ссылок.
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
    extract_pagination_links(s, source, BASE_URL, visited, queue)
    time.sleep(random.uniform(1, 3))
    extract_pagination_links(s, url, BASE_URL, visited, queue)    
    time.sleep(random.uniform(1, 3))
    add_links_to_list(visited, pagination_list)

print("Переходим к отбору ссылок на карточки")

###############################################
#   Собираем все ссылки карточек со странички #
###############################################

card_links = set() # Множество страниц карточек
card_queue = deque()

for l in visited:
    extract_card_links(s, l, BASE_URL, card_links, card_queue)
    while card_queue and len(card_links) < 5000:
        link = card_queue.popleft()
        if link in card_links:
            continue
        card_links.add(link)
    time.sleep(random.uniform(1, 3))

#####################################
#   Собираем информацию с карточек  #
#####################################


    
print(f"Обход занял {t.perf_counter() - start:.1f} сек")


print("***Программа работает & успесшно завершилась***")

sys.exit(f"Программа завершилась с кодом: {response.status_code}")
