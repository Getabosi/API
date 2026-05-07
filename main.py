import os
import json
import requests
from urllib.parse import quote
from datetime import datetime

GROUP_NAME = "PY-148"


def get_cat_image_with_text(user_text):
    encoded_text = quote(user_text)
    url = f"https://cataas.com/cat/says/{encoded_text}"

    response = requests.get(url, stream=True)
    if response.status_code == 200:
        return response.content
    else:
        raise Exception(f"Ошибка API: {response.status_code}")


def create_folder_on_yadisk(token, folder_name):
    url = "https://cloud-api.yandex.net/v1/disk/resources"
    headers = {"Authorization": f"OAuth {token}"}
    params = {"path": folder_name}

    resp = requests.get(url, headers=headers, params=params)
    if resp.status_code == 200:
        print(f"Папка '{folder_name}' уже существует")
        return

    resp = requests.put(url, headers=headers, params=params)
    if resp.status_code == 201:
        print(f"Папка '{folder_name}' создана")
    else:
        print(f"Ошибка создания папки: {resp.status_code} - {resp.text}")


def upload_file_to_yadisk(token, folder_name, file_name, file_content):
    path_on_disk = f"{folder_name}/{file_name}.jpg"
    url = "https://cloud-api.yandex.net/v1/disk/resources/upload"
    headers = {"Authorization": f"OAuth {token}"}
    params = {"path": path_on_disk, "overwrite": "true"}

    resp = requests.get(url, headers=headers, params=params)
    if resp.status_code != 200:
        raise Exception(f"Не удалось получить ссылку: {resp.text}")

    upload_url = resp.json().get("href")

    resp_upload = requests.put(upload_url, data=file_content)
    if resp_upload.status_code == 201:
        print(f"Файл '{file_name}.jpg' успешно загружен")
        return path_on_disk
    else:
        raise Exception(f"Ошибка загрузки: {resp_upload.text}")


def get_file_size_from_yadisk(token, file_path):
    url = "https://cloud-api.yandex.net/v1/disk/resources"
    headers = {"Authorization": f"OAuth {token}"}
    params = {"path": file_path}

    resp = requests.get(url, headers=headers, params=params)
    if resp.status_code == 200:
        return resp.json().get("size", 0)
    else:
        return None


def save_json_report(report_data, filename="backup_info.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=4, ensure_ascii=False)
    print(f"Отчёт сохранён в {filename}")


def main():
    user_text = input("Введите текст для картинки с котом: ").strip()
    if not user_text:
        print("Текст не может быть пустым!")
        return

    token = input("Введите ваш OAuth-токен Яндекс.Диска: ").strip()
    if not token:
        print("Токен не может быть пустым!")
        return

    try:
        print("Запрашиваем картинку кота...")
        image_data = get_cat_image_with_text(user_text)
        print(f"Размер картинки: {len(image_data)} байт")

        create_folder_on_yadisk(token, GROUP_NAME)

        uploaded_path = upload_file_to_yadisk(token, GROUP_NAME, user_text, image_data)

        file_size = get_file_size_from_yadisk(token, uploaded_path)

        report = {
            "group_name": GROUP_NAME,
            "uploaded_file": {
                "name": f"{user_text}.jpg",
                "path": uploaded_path,
                "size_bytes": file_size,
                "size_mb": round(file_size / (1024 * 1024), 2) if file_size else None,
                "source_api": "https://cataas.com",
                "user_text": user_text,
            },
            "backup_date": datetime.now().isoformat(),
        }

        save_json_report(report)

        print("\nГотово! Картинка и отчёт успешно созданы.")

    except Exception as e:
        print(f"\nОшибка: {e}")


if __name__ == "__main__":
    main()
