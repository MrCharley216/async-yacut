import os
import re
import asyncio
import aiohttp

from dotenv import load_dotenv
from werkzeug.utils import secure_filename

API_HOST = 'https://cloud-api.yandex.net/'
API_VERSION = 'v1'
DISK_INFO_URL = f'{API_HOST}{API_VERSION}/disk/'
BASE_URL = 'https://cloud-api.yandex.net/v1/disk/resources/upload'
VALID_SHORT_PATTERN = re.compile(r'^[A-Za-z0-9]+$')
MAX_CUSTOM_ID_LENGTH = 16

load_dotenv()
DISK_TOKEN = os.environ.get('DISK_TOKEN')

AUTH_HEADERS = {
    'Authorization': f'OAuth {DISK_TOKEN}'
}


async def upload_files_to_yadisk(files):
    if not files:
        return []
    async with aiohttp.ClientSession() as session:
        tasks = [
            upload_file_and_get_url(session, file)
            for file in files
        ]
        urls = await asyncio.gather(*tasks)
        return urls


async def upload_file_and_get_url(session, file):
    filename = secure_filename(file.filename)
    if not filename:
        raise ValueError('Недопустимое имя файла')
    disk_path = f'app:/{filename}'
    async with session.get(
            BASE_URL,
            params={
                'path': disk_path,
                'overwrite': 'true'
            },
            headers=AUTH_HEADERS
    ) as response:
        data = await response.json()
        upload_url = data.get('href')
        if response.status >= 400 or not upload_url:
            raise RuntimeError(
                data.get(
                    'message',
                    'Не удалось получить ссылку для загрузки файла'
                )
            )
    file_bytes = file.read()
    if hasattr(file, 'seek'):
        file.seek(0)
    async with session.put(
            upload_url,
            data=file_bytes
    ) as response:
        if response.status not in (201, 202):
            raise RuntimeError(await response.text())

    async with session.get(
            f'{DISK_INFO_URL}resources/download',
            params={'path': disk_path},
            headers=AUTH_HEADERS
    ) as response:
        data = await response.json()
        download_url = data.get('href')
        if response.status >= 400 or not download_url:
            raise RuntimeError(
                data.get(
                    'message',
                    'Не удалось получить ссылку для скачивания файла'
                )
            )
        return download_url
