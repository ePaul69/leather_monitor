import runpy
import sys 



STAGES = [
    ("СБОР ССЫЛОК", "collect_links.py"),
    ("ПАРСИНГ",     "pilot.py"),
    ("НОРМАЛИЗАЦИЯ","normalize_cards.py"),
    ("КАРАНТИН",    "quarantine.py"),
    ("АНАЛИТИКА",   "leather_analitics.py"),
]

for banner, script in STAGES:
    print(f"\n=== {banner}: {script} ===")
    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        if e.code not in (None, 0):
            print(f"!!! Стадия {script} завершилась с кодом {e.code}")
            break
    except Exception as e:
        print(f"!!! Ошибка в {script}: {e!r}")
        break
else:
    print("\n=== ЦИКЛ ЗАВЕРШЁН: все стадии отработали ===")
