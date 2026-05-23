# Lab7 — выкачивание обоев и агрегация погоды

Два консольных приложения на Python (лабораторная работа №7).

## Установка

```bash
cd c:\My\Univer\VT\Lab7
pip install -r requirements.txt
```

## 1. Краулер обоев WallpaperCave (задание 2)

Скачивает обои с категории сайта и раскладывает по папкам — одна папка на альбом (раздел).

```bash
python -m image_crawler.main "https://wallpape  rcave.com/categories/anime-manga" "./downloads" --max-albums 3 --max-per-album 5
```

Параметры:

| Аргумент | Описание |
|----------|----------|
| `url` | URL категории (`/categories/...`) или альбома (`*-wallpapers`) |
| `output_dir` | Локальный каталог для сохранения |
| `--max-albums N` | Ограничить число альбомов (для демо) |
| `--max-per-album M` | Ограничить число файлов в альбоме |

Пример только одного альбома:

```bash
python -m image_crawler.main "https://wallpapercave.com/attack-on-titan-wallpapers" "./downloads/single"
```

Структура результата:

```
downloads/
  attack-on-titan-wallpapers/
    0000_wp1837539.jpg
    ...
  bleach-wallpapers/
    ...
```

## 2. Агрегатор погоды (задание 3)

Для указанного города собирает прогноз **температуры на завтра** с пяти сервисов и выводит среднее.

Источники:

| Сервис | Способ |
|--------|--------|
| wttr.in | JSON API |
| open-meteo.com | REST API |
| 7timer.info | JSON API |
| yr.no (api.met.no) | REST API MET Norway |
| meteoblue.com | HTML-страница прогноза |

```bash
python -m weather_aggregator.main "Москва"
python -m weather_aggregator.main "Minsk" --lang en
```

Пример вывода (Москва):

```
Source                 Temp (C)  Note
--------------------------------------------------
wttr.in                    18.0
open-meteo.com             17.8
7timer.info                18.5
yr.no                      18.7
meteoblue.com              15.5
--------------------------------------------------
AVERAGE                    17.7  (5/5 sources)
```

Геокодирование города выполняется через [Nominatim](https://nominatim.openstreetmap.org/) (OpenStreetMap).

## Примечания

- Используйте умеренную частоту запросов; приложения делают паузы между загрузками.
- Парсер обоев рассчитан на структуру [wallpapercave.com](https://wallpapercave.com).
- Дополнительные модули `gismeteo.py` и `timeanddate.py` оставлены в проекте; timeanddate.com блокирует автоматические запросы (Cloudflare), поэтому в основном списке используются стабильные API.
