
docker-compose up --build
docker-compose down

http://0.0.0.0:8000/api/docs

8711aa648ffffff
http://localhost:8000/hex?hex=8a11aa648367fff
http://localhost:8000/avg?resolution=0
http://localhost:8000/bbox?border=56.035953/37.911440,56.280315/37.589786,56.0/37.182514
http://localhost:8000/bbox_kml?border=56.0/38.0,56.01/38.01,56.02/38.0,56.01/37.99,56.0/38.0

56.035953/37.911440,56.280315/37.589786,56.0/37.182514

56.035953/37.911440,56.280315/37.589786,56.0/37.182514
56.0/38.0,56.01/38.01,56.02/38.0,56.01/37.99,56.0/38.0
56.035953/37.911440,56.280315/37.589786,56.280315/37.589786


https://earth.google.com/web/?spm=a2ty_o01.29997173.0.0.6bfc55fbdsx9ip


## Разработка

<a id="линтеры-и-форматеры"></a>
**Запуск линтеров перед коммитом**

Форматирование
```text
uv run black .
```
Линтинг + автоисправление
```text
uv run ruff check . --fix
```
Глубокая проверка (Pylint)
```text
uv run pylint backend/
```
Поиск мёртвого кода
```text
uv run vulture backend/ vulture-whitelist.py
```


