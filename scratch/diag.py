import requests
from bs4 import BeautifulSoup
from func import normalise_url

s = requests.Session()
s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 YaBrowser/26.11.0.0 Safari/537.36"
})

response = s.get("https://www.tavro-kozha.ru/leather/", timeout=(5, 15))
print("Статус:", response.status_code, "| длина:", len(response.text))

# сохраняем — это наша улика, с ней можно работать без сети
with open("data/page_debug.html", "w", encoding="utf-8") as f:
    f.write(response.text)

soup = BeautifulSoup(response.text, "lxml")

pgn = soup.find_all("a", class_="pagination__link pagination__link--number")
crd = soup.find_all("a", class_="card-preview-content__title")
print(f"Пагинаций найдено: {len(pgn)}")
print(f"Карточек найдено: {len(crd)}")

# и та же функция, что в основном скрипте — проверяем и её
links = normalise_url(crd, "https://www.tavro-kozha.ru/")
print(f"Через normalise_url: {len(links)} ссылок")
for l in links[:3]:
    print("   ", l)