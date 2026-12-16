import requests
import json
import os
from config import TOKEN

class IPService:

    def get_ip(self):
        response = requests.get('https://api.ipify.org')
        return response.text

class GeoService:
    def get_geo_info(self, ip_adress):
        url = f'https://ipinfo.io/{ip_adress}/geo'
        response = requests.get(url)
        return response.json()

def save_to_json(data, filename):
    with open(filename, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

class YandexDiskService:
    def __init__(self, token):
        self.token = token

    def create_folder(self, folder_name):
        url = f'https://cloud-api.yandex.net/v1/disk/resources?path=/{folder_name}'
        headers = {'Authorization': f'OAuth {self.token}'}
        response = requests.put(url, headers=headers)
        print("Статус создания папки:", response.status_code)
        print("Ответ создания папки:", response.json())
        return response.json()

    def upload_file(self, file_path, folder_name):
        # Формируем правильный путь: если папка есть, добавляем её, если нет - кладем в корень
        if folder_name:
            url = f'https://cloud-api.yandex.net/v1/disk/resources/upload?path=/{folder_name}/{file_path}'
        else:
            url = f'https://cloud-api.yandex.net/v1/disk/resources/upload?path=/{file_path}'

        headers = {'Authorization': f'OAuth {self.token}'}
        response = requests.get(url, headers=headers)

        # Проверяем, что ответ успешный, прежде чем брать 'href'
        if response.status_code == 200:
            upload_url = response.json()['href']
            with open(file_path, 'rb') as file:
                requests.put(upload_url, files={'file': file})
            print(f"Файл {file_path} успешно загружен в папку {folder_name or 'корень'}!")
        else:
            print("Ошибка при получении ссылки для загрузки:", response.json())

        with open(file_path, 'rb') as file:
            requests.put(upload_url, files={'file': file})


def main():
    ip_service = IPService()
    geo_service = GeoService()
    disk_service = YandexDiskService(TOKEN)

    my_ip = ip_service.get_ip()
    geo_data = geo_service.get_geo_info(my_ip)

    save_to_json(geo_data, 'my_ip_info.json')

    disk_service.create_folder('IP_Geo_Project')
    print("Данные сохранены локально.")

    disk_service.upload_file('my_ip_info.json', 'IP_Geo_Project')
    # disk_service.upload_file('my_ip_info.json', '')
    print("Файл успешно загружен на Яндекс.Диск!")

    os.remove('my_ip_info.json')
    print("Временный файл удален с компьютера.")

if __name__ == '__main__':
    main()

