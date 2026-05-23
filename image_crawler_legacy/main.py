"""
Модуль для автоматического скачивания изображений с веб-страниц.
Получает URL и сохраняет все найденные картинки в локальный каталог.
"""

import os
import sys
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup


def download_images(url: str, output_folder: str) -> None:
    """Скачивает все изображения с указанного URL в целевую папку."""
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Создана папка: {output_folder}")

    # Разбили длинную строку с User-Agent на две, чтобы уложиться в лимит PEP 8
    user_agent = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    headers = {"User-Agent": user_agent}

    try:
        # Добавлен timeout=10, чтобы избежать бесконечного зависания
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    # Заменили общий Exception на специфичный для requests
    except requests.RequestException as e:
        print(f"Ошибка при загрузке страницы {url}: {e}")
        return

    soup = BeautifulSoup(response.text, "html.parser")
    img_tags = soup.find_all("img")

    if not img_tags:
        print("Изображений на странице не найдено.")
        return

    print(f"Найдено потенциальных изображений: {len(img_tags)}")

    downloaded_count = 0
    for img in img_tags:
        src_attr = img.get("src")
        # Проверяем, что src существует и является строкой (убирает ошибку Pylance)
        if not src_attr or not isinstance(src_attr, str):
            continue

        img_url = urljoin(url, src_attr)
        clean_url_path = urlparse(img_url).path
        filename = os.path.basename(clean_url_path)

        if not filename or "." not in filename:
            filename = f"image_{downloaded_count + 1}.jpg"

        save_path = os.path.join(output_folder, filename)

        try:
            # Здесь тоже добавлен timeout=10
            img_resp = requests.get(img_url, headers=headers, timeout=10)
            if img_resp.status_code == 200:
                with open(save_path, "wb") as handler:
                    handler.write(img_resp.content)
                print(f"Успешно скачано: {filename}")
                downloaded_count += 1
        except requests.RequestException as e:
            print(f"Не удалось скачать {img_url}: {e}")

    print(f"\nГотово! Всего скачано изображений: {downloaded_count}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Ошибка: Недостаточно аргументов.")
        print("Использование: python main.py <URL> <путь_к_папке>")
        sys.exit(1)

    target_url = sys.argv[1]
    folder_to_save = sys.argv[2]

    download_images(target_url, folder_to_save)