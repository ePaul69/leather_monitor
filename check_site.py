import requests
import sys
import time



source = "https://www.tavro-kozha.ru/leather/"

s = requests.Session()

s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 YaBrowser/26.11.0.0 Safari/537.36"
})


response = s.get(source, timeout=(5, 15))


if  response.status_code == 200:
    text = response.text[:500]
    print(len(response.text))
    print(response.text)
    cnt = response.text.count("/catalog/")
    print("В тексте " + str(cnt) + " вхождений /catalog/")
    
   
    print("***Программа работает & успесшно завершилась***")
else:
    sys.exit(f"Программа завершилась с кодом: {response.status_code}")
