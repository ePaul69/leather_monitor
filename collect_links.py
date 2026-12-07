import requests
import sys
import time, random
import time as t
from func import extract_pagination_links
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

visited = set()
queue = deque([source])
while queue and len(visited) < 200:
    url = queue.popleft()
    if url in visited:
        continue
    visited.add(url)
    extract_pagination_links(s, source, links, BASE_URL, visited, queue)
    extract_pagination_links(s, url, links, BASE_URL, visited, queue)    
    time.sleep(random.uniform(1, 3))

i = 0
for l in links:
    print(f"{i}) {l}")
    i += 1

    
print(f"Обход занял {t.perf_counter() - start:.1f} сек")


print("***Программа работает & успесшно завершилась***")

sys.exit(f"Программа завершилась с кодом: {response.status_code}")
