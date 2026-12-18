import requests
import sys
import time
import re


source = "https://www.tavro-kozha.ru/leather/"

s = requests.Session()

s.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 YaBrowser/26.11.0.0 Safari/537.36"
})


response = s.get(source, timeout=(5, 15))

def lnk_slice(text):
    lnk = re.match(r'^[^"]*', text[:150]).group()
    lnk_list.append(lnk)
  

if  response.status_code == 200:
    txt = response.text
    print(response.text[:300])
    cnt = txt.count("/catalog/")
    print("В тексте " + str(cnt) + " вхождений /catalog/")

    lnk_list = []

    i = 0
    for i in range(10):
        lnk_1 = txt.find("/catalog/")
        if lnk_1 == -1: break
        lnk_txt_1 = lnk_slice(txt[lnk_1:])
        txt = txt[lnk_1 + 1:]
        

    j = 0  
    for j in range(len(lnk_list)):
        print(f"{j + 1} {lnk_list[j]}")

        
    

    print("***Программа работает & успесшно завершилась***")
else:
    sys.exit(f"Программа завершилась с кодом: {response.status_code}")
