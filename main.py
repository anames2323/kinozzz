# -*- coding: utf-8 -*-
from datetime import timedelta, date
import requests
import asyncio
import aiohttp
import re
import sqlite3
import json
import os
import time
from datetime import date
from aiogram import Bot, Dispatcher, executor, types
from aiogram.dispatcher.filters.state import StatesGroup, State
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram.dispatcher import FSMContext
from aiogram.types import ParseMode, InputMediaPhoto
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from keyboards import *
from config import *
from pagination import InlinePagination, InlinePagination2, FavoritesPagination, NewsPagination
from db import Sqliter

from dotenv import load_dotenv
load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')

if not BOT_TOKEN:
    raise ValueError("❌ Токен бота не найден в переменных окружения. Проверьте файл .env")

bot = Bot(token=BOT_TOKEN, parse_mode='HTML')
admin_id = admins
chatid = chat
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)
scheduler = AsyncIOScheduler()
db = Sqliter('database.db')

category_list = {'films': 'Фильмы', 'serials' : 'Сериалы','series' : 'Сериалы', 'cartoons':'Мультфильмы', 'cartoon':'Мультфильмы', 'cartoon-serials' : 'Мультсериалы', 'cartoon-series': 'Мультсериалы', 'anime-film': 'Аниме-фильмы', 'anime' : 'Аниме-фильмы', 'anime-serials' : 'Аниме-сериалы', 'anime-series' : 'Аниме-сериалы', 'tv-shows' : 'ТВ-Шоу', 'tv-show': 'ТВ-Шоу', 'film': 'Фильмы'}
last_domain = ''
PLAY_URL = 'https://kunozzz-bot.fun/play/?id='
TRAILER_URL = 'https://kunozzz-bot.fun/trailer/?id='

FAKE_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept-Encoding': 'gzip, deflate, br',
    'DNT': '1',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1',
}

class GetUserInfo(StatesGroup):
    us_zapros_video = State()
    us_zapros_film = State()
    us_zapros_serial = State()
    us_zapros_animefilm = State()
    us_zapros_animeser = State()
    us_zapros_cartoon = State()
    us_zapros_cartoonser = State()
    us_zapros_tv = State()
    us_zapros_film_number = State()
    us_zapros_serial_number = State()
    us_zapros_animefilm_number = State()
    us_zapros_animeser_number = State()
    us_zapros_cartoon_number = State()
    us_zapros_cartoonser_number = State()
    us_zapros_tv_number = State()


database = open("users_id.txt", "r", encoding="utf-8")
datausers = set()
for line in database:
    datausers.add(line.strip())
database.close()

async def add_collection(data):
    with open('collections.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_news_films(data):
    with open('news_films.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_news_serials(data):
    with open('news_serials.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_news_show(data):
    with open('news_show.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_popular_films(data):
    with open('popular_films.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_popular_series(data):
    with open('popular_series.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_popular_cartoon(data):
    with open('popular_cartoon.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_popular_cartoon_serials(data):
    with open('popular_cartoon_serials.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_popular_anime(data):
    with open('popular_anime.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_popular_anime_serials(data):
    with open('popular_anime_serials.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def add_popular_show(data):
    with open('popular_show.json', 'w', encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

async def update_popular():
    print('update_popular | Начинаю проверку на наличие новых популярных фильмов.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых популярных фильмов.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1673051707.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc&sort=-views&type=films&limit=50', timeout=None) as response:
            response = await response.json()
    popular_films = []
    results = response['results']
    for result in results:
        film_id = result['id']
        name = result['name']
        type = category_list[result['type']]
        year = result["year"]
        poster = result["poster"]
        try:
            kinopoisk = result["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = result["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = result["quality"]
        except KeyError:
            quality = None
        try:
            country = result["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        try:
            genre = result['genre'].values()
            genre = ', '.join(genre)
        except KeyError:
            genre = ''
        popular_films.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'kinopoisk': kinopoisk, 'imdb': imdb})
    data = {'data': popular_films}
    await add_popular_films(data)
    print('update_popular | Начинаю проверку на наличие новых популярных сериалов.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых популярных сериалов.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1673051707.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc&sort=-views&type=serials&join_seasons=false&limit=50', timeout=None) as response:
            response = await response.json()
    popular_series = []
    results = response['results']
    for result in results:
        film_id = result['id']
        name = result['name']
        type = category_list[result['type']]
        year = result["year"]
        poster = result["poster"]
        try:
            kinopoisk = result["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = result["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = result["quality"]
        except KeyError:
            quality = None
        try:
            country = result["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        try:
            genre = result['genre'].values()
            genre = ', '.join(genre)
        except KeyError:
            genre = ''
        popular_series.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'kinopoisk': kinopoisk, 'imdb': imdb})
    data = {'data': popular_series}
    current_date = date.today()
    await add_popular_series(data)
    print('update_popular | Проверка завершена.')
    await bot.send_message(chat_id=chatid, text=f'✅ <b>{current_date}</b> | Проверка раздела <b>«Популярное»</b> успешно завершена.\n🏅 Популярные <b>фильмы</b> и <b>сериалы</b> успешно обновлены и добавлены.\n\n👉 @kunozzz_bot')

async def update_popular_mult():
    print('update_popular | Начинаю проверку на наличие новых популярных мультфильмов.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых популярных мультфильмов.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1673051707.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc&sort=-views&type=cartoon&limit=50', timeout=None) as response:
            response = await response.json()
    popular_cartoon = []
    results = response['results']
    for result in results:
        film_id = result['id']
        name = result['name']
        type = category_list[result['type']]
        year = result["year"]
        poster = result["poster"]
        try:
            kinopoisk = result["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = result["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = result["quality"]
        except KeyError:
            quality = None
        try:
            country = result["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        try:
            genre = result['genre'].values()
            genre = ', '.join(genre)
        except KeyError:
            genre = ''
        popular_cartoon.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'kinopoisk': kinopoisk, 'imdb': imdb})
    data = {'data': popular_cartoon}
    await add_popular_cartoon(data)
    print('update_popular | Начинаю проверку на наличие новых популярных мультсериалов.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых популярных мультсериалов.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1673051707.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc&sort=-views&type=cartoon-serials&join_seasons=false&limit=50', timeout=None) as response:
            response = await response.json()
    popular_cartoon_serials = []
    results = response['results']
    for result in results:
        film_id = result['id']
        name = result['name']
        type = category_list[result['type']]
        year = result["year"]
        poster = result["poster"]
        try:
            kinopoisk = result["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = result["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = result["quality"]
        except KeyError:
            quality = None
        try:
            country = result["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        try:
            genre = result['genre'].values()
            genre = ', '.join(genre)
        except KeyError:
            genre = ''
        popular_cartoon_serials.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'kinopoisk': kinopoisk, 'imdb': imdb})
    data = {'data': popular_cartoon_serials}
    current_date = date.today()
    await add_popular_cartoon_serials(data)
    print('update_popular | Проверка завершена.')
    await bot.send_message(chat_id=chatid, text=f'✅ <b>{current_date}</b> | Проверка раздела <b>«Популярное»</b> успешно завершена.\n🏅 Популярные <b>мультфильмы</b> и <b>мультсериалы</b> успешно обновлены и добавлены.\n\n👉 @kunozzz_bot')

async def update_popular_anime():
    print('update_popular | Начинаю проверку на наличие новых популярных аниме.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых популярных аниме.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1673051707.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc&sort=-views&type=anime&limit=50', timeout=None) as response:
            response = await response.json()
    popular_anime = []
    results = response['results']
    for result in results:
        film_id = result['id']
        name = result['name']
        type = category_list[result['type']]
        year = result["year"]
        poster = result["poster"]
        try:
            kinopoisk = result["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = result["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = result["quality"]
        except KeyError:
            quality = None
        try:
            country = result["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        try:
            genre = result['genre'].values()
            genre = ', '.join(genre)
        except KeyError:
            genre = ''
        popular_anime.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'kinopoisk': kinopoisk, 'imdb': imdb})
    data = {'data': popular_anime}
    await add_popular_anime(data)
    print('update_popular | Начинаю проверку на наличие новых популярных аниме-сериалов.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых популярных аниме-сериалов.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1673051707.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc&sort=-views&type=anime-serials&join_seasons=false&limit=50', timeout=None) as response:
            response = await response.json()
    popular_anime_serials = []
    results = response['results']
    for result in results:
        film_id = result['id']
        name = result['name']
        type = category_list[result['type']]
        year = result["year"]
        poster = result["poster"]
        try:
            kinopoisk = result["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = result["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = result["quality"]
        except KeyError:
            quality = None
        try:
            country = result["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        try:
            genre = result['genre'].values()
            genre = ', '.join(genre)
        except KeyError:
            genre = ''
        popular_anime_serials.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'imdb': imdb, 'kinopoisk': kinopoisk})
    data = {'data': popular_anime_serials}
    current_date = date.today()
    await add_popular_anime_serials(data)
    print('update_popular | Проверка завершена.')
    await bot.send_message(chat_id=chatid, text=f'✅ <b>{current_date}</b> | Проверка раздела <b>«Популярное»</b> успешно завершена.\n🏅 Популярные <b>аниме-фильмы</b> и <b>аниме-сериалы</b> успешно обновлены и добавлены.\n\n👉 @kunozzz_bot')

async def update_popular_show():
    print('update_popular | Начинаю проверку на наличие новых популярных ТВ-шоу.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых популярных ТВ-шоу.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1673051707.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc&sort=-views&type=show&limit=50', timeout=None) as response:
            response = await response.json()
    popular_show = []
    results = response['results']
    for result in results:
        film_id = result['id']
        name = result['name']
        type = category_list[result['type']]
        year = result["year"]
        poster = result["poster"]
        try:
            kinopoisk = result["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = result["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = result["quality"]
        except KeyError:
            quality = None
        try:
            country = result["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        try:
            genre = result['genre'].values()
            genre = ', '.join(genre)
        except KeyError:
            genre = ''
        popular_show.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'imdb': imdb, 'kinopoisk': kinopoisk})
    data = {'data': popular_show}
    current_date = date.today()
    await add_popular_show(data)
    print('update_popular | Проверка завершена.')
    await bot.send_message(chat_id=chatid, text=f'✅ <b>{current_date}</b> | Проверка раздела <b>«Популярное»</b> успешно завершена.\n🏅 Популярные <b>ТВ-шоу</b> успешно обновлены и добавлены.\n\n👉 @kunozzz_bot')

async def update_domain():
    global last_domain
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1665331096.bhcesh.me/embed-domain?token=43ca406fc21bb2c41b3909543005ddfc') as response:
            response = await response.json()
    domain = response["domain"]
    if domain != last_domain:
        db.update_domain(domain)
        last_domain = domain

async def update_news_films():
    print('update_news_films | Начинаю проверку на наличие новых фильмов.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых фильмов.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1664409738.bhcesh.me/video/news?limit=50&type=films&token=43ca406fc21bb2c41b3909543005ddfc&year=2025', timeout=None) as response:
            response = await response.json()
    results = response['results']
    print(len(results))
    results = [result1['id'] for result1 in results]
    results = list(set(results))
    print(len(results))
    news_films = []
    for result in results:
        film_id = result
        async with aiohttp.ClientSession() as session:
            async with session.get(f'https://api1663355922.bhcesh.me/franchise/details?token=43ca406fc21bb2c41b3909543005ddfc&id={film_id}', timeout=None) as response:
                film_data = await response.json()
        name = film_data['name']
        type = category_list[film_data['type']]
        year = film_data["year"]
        poster = film_data["poster"]
        try:
            kinopoisk = film_data["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = film_data["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = film_data["quality"]
        except KeyError:
            quality = None
        try:
            country = film_data["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        print(name)
        try:
            genre = film_data['genre'].values()
            genre = ', '.join(genre)
        except:
            genre = ''
        news_films.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'imdb': imdb, 'kinopoisk': kinopoisk})
        await asyncio.sleep(3)
    news_films = {'data': news_films}
    current_date = date.today()
    await add_news_films(news_films)
    print('update_news_films | Проверка завершена.')
    await bot.send_message(chat_id=chatid, text=f'✅ <b>{current_date}</b> | Проверка раздела <b>«Новинки»</b> успешно завершена.\n🆕 Новые <b>фильмы</b> добавлены.\n\n👉 @kunozzz_bot')

async def update_news_serials():
    print('update_news_serials | Начинаю проверку на наличие новых сериалов.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых сериалов.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1664409738.bhcesh.me/video/news?limit=50&join_seasons=false&type=serials&token=43ca406fc21bb2c41b3909543005ddfc&year=2025', timeout=None) as response:
            response = await response.json()
    results = response['results']
    print(len(results))
    results = [result1['id'] for result1 in results]
    results = list(set(results))
    print(len(results))
    news_serials = []
    for result in results:
        film_id = result
        async with aiohttp.ClientSession() as session:
            async with session.get(f'https://api1663355922.bhcesh.me/franchise/details?token=43ca406fc21bb2c41b3909543005ddfc&id={film_id}&join_seasons=false', timeout=None) as response:
                film_data = await response.json()
        name = film_data['name']
        type = category_list[film_data['type']]
        year = film_data["year"]
        poster = film_data["poster"]
        try:
            kinopoisk = film_data["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = film_data["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = film_data["quality"]
        except KeyError:
            quality = None
        try:
            country = film_data["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        print(name)
        try:
            genre = film_data['genre'].values()
            genre = ', '.join(genre)
        except:
            genre = ''
        news_serials.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'imdb': imdb, 'kinopoisk': kinopoisk})
        await asyncio.sleep(3)
    news_serials = {'data': news_serials}
    current_date = date.today()
    await add_news_serials(news_serials)
    print('update_news_serials | Проверка завершена.')
    await bot.send_message(chat_id=chatid, text=f'✅ <b>{current_date}</b> | Проверка раздела <b>«Новинки»</b> успешно завершена.\n🆕 Новые <b>сериалы</b> добавлены.\n\n👉 @kunozzz_bot')

async def update_news_show():
    print('update_news_cartoon | Начинаю проверку на наличие новых ТВ-шоу.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых ТВ-шоу.\n🕘 Пожалуйста, подождите..')
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1664409738.bhcesh.me/video/news?limit=300&type=show&token=43ca406fc21bb2c41b3909543005ddfc&year=2025', timeout=None) as response:
            response = await response.json()
    results = response['results']
    print(len(results))
    results = [result1['id'] for result1 in results]
    results = list(set(results))
    print(len(results))
    news_show = []
    for result in results:
        film_id = result
        async with aiohttp.ClientSession() as session:
            async with session.get(f'https://api1663355922.bhcesh.me/franchise/details?token=43ca406fc21bb2c41b3909543005ddfc&id={film_id}&join_seasons=false', timeout=None) as response:
                film_data = await response.json()
        name = film_data['name']
        type = category_list[film_data['type']]
        year = film_data["year"]
        poster = film_data["poster"]
        try:
            kinopoisk = film_data["kinopoisk"]
        except KeyError:
            kinopoisk = None
        try:
            imdb = film_data["imdb"]
        except KeyError:
            imdb = None
        try:
            quality = film_data["quality"]
        except KeyError:
            quality = None
        try:
            country = film_data["country"].values()
            country = ', '.join(country)
        except:
            country = ''
        print(name)
        try:
            genre = film_data['genre'].values()
            genre = ', '.join(genre)
        except:
            genre = ''
        news_show.append({'id':film_id, 'name': name, 'year': year,'quality':quality,'genre':genre, 'type':type,'country':country,'poster':poster, 'imdb': imdb, 'kinopoisk': kinopoisk})
        await asyncio.sleep(3)
    news_show = {'data': news_show}
    current_date = date.today()
    await add_news_show(news_show)
    print('update_news_show | Проверка завершена.')
    await bot.send_message(chat_id=chatid, text=f'✅ <b>{current_date}</b> | Проверка раздела <b>«Новинки»</b> успешно завершена.\n🆕 Новые <b>ТВ-шоу</b> добавлены.\n\n👉 @kunozzz_bot')

async def update_collections():
    print('update_collections | Начинаю проверку на наличие новых подборок.')
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых подборок.\n🕘 Пожалуйста, подождите..')
    
    # Загружаем существующие подборки из файла
    with open('collections.json', 'r', encoding="utf-8") as f:
        collections = json.load(f)
    
    # Инициализируем пустой список для данных подборок
    existing_collections_data = []
    
    # Если в файле уже есть данные, загружаем их
    if 'data' in collections:
        existing_collections_data = collections['data']
    
    # Получаем новые данные с API
    async with aiohttp.ClientSession() as session:
        async with session.get(f'https://api1662739038.bhcesh.me/collection?page=1&token=43ca406fc21bb2c41b3909543005ddfc') as response:
            response = await response.json()
    
    test_number = response['total'] - (20*round(response['total']/20))
    if test_number < 10 and test_number > 0:
        pages = round(response['total']/20)+1
    else:
        pages = round(response['total']/20)
    
    new_collections_data = []
    
    for page in range(1, pages+1):
        async with aiohttp.ClientSession() as session:
            async with session.get(f'https://api1662739038.bhcesh.me/collection?page={page}&token=43ca406fc21bb2c41b3909543005ddfc') as response:
                response = await response.json()
        
        collection_results = [(collection_items['id'], collection_items['name']) for collection_items in response['results']]
        new_collections_data.extend(collection_results)
        await asyncio.sleep(3)
    
    # Объединяем старые и новые данные, удаляем дубликаты
    all_collections_data = list(set(existing_collections_data + new_collections_data))
    
    # Сортируем по ID
    all_collections_data = sorted(all_collections_data, key=lambda k: k[0], reverse=False)
    
    # Сохраняем обновленные данные
    collections['data'] = all_collections_data
    
    current_date = date.today()
    await add_collection(collections)
    print('update_collections | Проверка завершена.')
    await bot.send_message(chat_id=admin_id, text=f'✅ <b>{current_date}</b> | Проверка успешно завершена.\n🎞️ Подборки обновлены.')

async def update_collections_films():
    new_films_count = 0
    await bot.send_message(chat_id=admin_id, text='🔃 Запущена проверка на наличие новых видеоматериалов в подборках.\n🕘 Пожалуйста, подождите..')
    print('update_collections_films | Начинаю проверку на наличие новых фильмов в подборках.')
    with open('collections.json', 'r', encoding="utf-8") as f:
        collections = json.load(f)
    
    for collection_items in collections['data']:
        collection_id = collection_items[0]
        collections_films = db.get_films(collection_id)
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f'https://api1662830368.bhcesh.me/list?collection_id={collection_id}&token=43ca406fc21bb2c41b3909543005ddfc', timeout=aiohttp.ClientTimeout(total=30)) as response:
                    response = await response.json()
            
            test_number = response['total'] - (500*round(response['total']/500))
            if test_number < 250 and test_number > 0:
                pages = round(response['total']/500)+1
            else:
                pages = round(response['total']/500)
            print(f'Коллекция {collection_id}: Страниц: {pages}')
            await asyncio.sleep(3)
            
            for page in range(1, pages+1):
                print(f'Коллекция {collection_id} Страница: {page}')
                try:
                    async with aiohttp.ClientSession() as session:
                        async with session.get(f'https://api1662830368.bhcesh.me/list?page={page}&collection_id={collection_id}&limit=500&token=43ca406fc21bb2c41b3909543005ddfc', timeout=aiohttp.ClientTimeout(total=30)) as response:
                            response = await response.json()
                    try:
                        films = response['results']
                    except KeyError:
                        print(f"Ошибка в ответе API: {response}")
                        continue
                        
                    for film in films:
                        collection_ids = [film_[1] for film_ in collections_films]
                        if str(film['id']) not in collection_ids:
                            new_films_count +=1
                            try:
                                genre = film['genre'].values()
                                genre = ', '.join(genre)
                            except KeyError:
                                genre = ''
                            
                            try:
                                kinopoisk = film.get("kinopoisk")
                            except:
                                kinopoisk = None
                            try:
                                imdb = film.get("imdb")
                            except:
                                imdb = None
                            try:
                                quality = film.get("quality")
                            except:
                                quality = None
                            try:
                                country = film.get("country")
                                if country and isinstance(country, dict):
                                    country = ', '.join(country.values())
                                else:
                                    country = ''
                            except:
                                country = ''
                            
                            data = [
                                collection_id, 
                                film['id'], 
                                film['name'], 
                                genre, 
                                film["year"], 
                                film['iframe_url'], 
                                film['poster'], 
                                film["type"],
                                kinopoisk,
                                imdb,
                                quality,
                                country
                            ]
                            print(f"Добавляем фильм: {film['name']}")
                            db.add_film(data)
                    
                    await asyncio.sleep(5)
                    
                except asyncio.TimeoutError:
                    print(f"Таймаут при получении страницы {page} коллекции {collection_id}")
                    continue
                except Exception as e:
                    print(f"Ошибка при обработке страницы {page}: {e}")
                    continue
            
            await asyncio.sleep(10)
            
        except asyncio.TimeoutError:
            print(f"Таймаут при получении коллекции {collection_id}")
            continue
        except Exception as e:
            print(f"Ошибка при обработке коллекции {collection_id}: {e}")
            continue
            
    current_date = date.today()
    await bot.send_message(chat_id=chatid, text=f'✅ <b>{current_date}</b> | Обновление раздела <b>«Подборки»</b> успешно завершено.\n🎬 Добавлено: <b>{new_films_count}</b> видео.\n\n👉 @kunozzz_bot')
    print('update_collections_films | Парсинг завершен.')

@dp.message_handler(commands=['update_collectionsfilms'])
async def fill_all_collections_command(message: types.Message):
    if message.from_user.id == admin_id:
        await update_collections_films()
    else:
        await message.answer("❌ У вас нет прав для выполнения этой команды.")

async def optimize_poster_url(photo_url):
    """Оптимизирует URL постера, добавляя параметр force=true"""
    if not photo_url or not photo_url.startswith(('http://', 'https://')):
        return "https://iili.io/fTl5DZv.jpg"  # Запасной постер
    
    # Добавляем только параметр force=true
    if '?' in photo_url:
        return f"{photo_url}&force=true"
    else:
        return f"{photo_url}?force=true"

async def send_photo_with_optimized_params(chat_id, photo_url, caption, reply_markup=None, message_id=None):
    """Отправляет фото с оптимизированными параметрами"""
    try:
        # Проверяем URL
        if not photo_url or not photo_url.startswith(('http://', 'https://')):
            print(f"Невалидный URL фото: {photo_url}")
            photo_url = "https://iili.io/fTl5DZv.jpg"
        
        # Оптимизируем URL с параметром force=true
        optimized_url = await optimize_poster_url(photo_url)
        print(f"Отправка постера с URL: {optimized_url[:100]}...")
        
        if message_id:
            await bot.edit_message_media(
                chat_id=chat_id,
                message_id=message_id,
                media=InputMediaPhoto(
                    media=optimized_url,
                    caption=caption
                ),
                reply_markup=reply_markup
            )
        else:
            await bot.send_photo(
                chat_id=chat_id,
                photo=optimized_url,
                caption=caption,
                reply_markup=reply_markup
            )
        return True
    except Exception as e:
        print(f"Ошибка при отправке фото: {e}")
        
        alternative_urls = []
        
        if '?' in photo_url:
            base_url = photo_url.split('?')[0]
            alternative_urls.append(base_url)
        
        alternative_urls.append(await optimize_poster_url(photo_url))
        
        if photo_url.startswith('https://'):
            alternative_urls.append(photo_url.replace('https://', 'http://'))
        elif photo_url.startswith('http://'):
            alternative_urls.append(photo_url.replace('http://', 'https://'))
        
        for alt_url in alternative_urls:
            try:
                print(f"Пробую альтернативный URL: {alt_url[:100]}...")
                if message_id:
                    await bot.edit_message_media(
                        chat_id=chat_id,
                        message_id=message_id,
                        media=InputMediaPhoto(
                            media=alt_url,
                            caption=caption
                        ),
                        reply_markup=reply_markup
                    )
                else:
                    await bot.send_photo(
                        chat_id=chat_id,
                        photo=alt_url,
                        caption=caption,
                        reply_markup=reply_markup
                    )
                print(f"Успешно отправлено с альтернативным URL")
                return True
            except Exception as alt_e:
                print(f"Альтернативный URL тоже не сработал: {alt_e}")
                continue
        
        try:
            print("Отправляю текстовое сообщение вместо фото...")
            if message_id:
                await bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=caption,
                    reply_markup=reply_markup,
                    parse_mode='HTML'
                )
            else:
                await bot.send_message(
                    chat_id=chat_id,
                    text=caption,
                    reply_markup=reply_markup,
                    parse_mode='HTML'
                )
            return False
        except Exception as e2:
            print(f"Ошибка при отправке текста: {e2}")
            return False

async def send_photo_safe(chat_id, photo_url, caption, reply_markup=None, message_id=None):
    """Безопасная отправка фото с оптимизированными параметрами"""
    # Используем новую функцию с оптимизированными параметрами
    return await send_photo_with_optimized_params(chat_id, photo_url, caption, reply_markup, message_id)

@dp.message_handler(commands=['start'], state="*")
async def send_welcome(message: types.Message, state: FSMContext):
    await state.finish()
    file = open('users_id.txt', 'r')
    text = file.read()
    if not str(message.from_user.id) in text:
        all_id = open("users_id.txt", "a", encoding="utf-8")
        all_id.write(str(f"{message.from_user.id}\n"))
        datausers.add(message.from_user.id)
        current_date = date.today()
        db.db_table_val(user_id=message.from_user.id, user_name=message.from_user.username, user_register=current_date)
    text = f'🎞️ <b><u>Kunozzz Bot</u></b> — уникальный в своём роде бот, который даст Вам возможность <b>бесплатно</b> наслаждаться новинками <b>Российского</b> и <b>зарубежного</b> кинематографа с <u>любого устройства</u>.'
    await send_photo_safe(
        chat_id=message.from_user.id,
        photo_url="https://iili.io/fufJ0ib.jpg",
        caption=text,
        reply_markup=inlinekeyboard
    )

@dp.callback_query_handler(text="popular_menu", state="*")
async def popular_menu(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTl7aMQ.jpg",
        caption='🚀 Вы перешли в раздел <b>«Популярное»</b>, здесь находятся видеоматериалы, которые <b>популярны</b> за последние несколько лет.\n\n<i>👉 Выберите <b>категорию</b>, в которой желаете выбрать <b>видеоматериал</b> для просмотра.</i>',
        reply_markup=popular_menu_kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="news_menu", state="*")
async def news_menu(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTl7d8X.jpg",
        caption='🆕 Вы перешли в раздел <b>«Новинки»</b>, здесь находятся <b>новые</b> видеоматериалы, которые были <b>добавлены</b> в течении последних суток.\n\n<i>👉 Выберите <b>категорию</b>, в которой желаете выбрать <b>видеоматериал</b> для просмотра.</i>',
        reply_markup=news_menu_kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="news_films", state="*")
async def news_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('news_films.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_films_back_", next_prefix="news_films_next_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("news_films_next_"))
async def next(call: types.CallbackQuery):
    with open('news_films.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('news_films_next_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_films_back_", next_prefix="news_films_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("news_films_back_"))
async def next(call: types.CallbackQuery):
    with open('news_films.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('news_films_back_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_films_back_", next_prefix="news_films_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="news_serials", state="*")
async def news_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('news_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_serials_back_", next_prefix="news_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("news_serials_next_"))
async def next(call: types.CallbackQuery):
    with open('news_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('news_serials_next_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_serials_back_", next_prefix="news_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("news_serials_back_"))
async def next(call: types.CallbackQuery):
    with open('news_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('news_serials_back_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_serials_back_", next_prefix="news_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="news_show", state="*")
async def news_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('news_show.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_show_back_", next_prefix="news_show_next_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("news_show_next_"))
async def next(call: types.CallbackQuery):
    with open('news_show.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('news_show_next_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_show_back_", next_prefix="news_show_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("news_show_back_"))
async def next(call: types.CallbackQuery):
    with open('news_show.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('news_show_back_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="news_show_back_", next_prefix="news_show_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню новинок
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="news_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="popular_films", state="*")
async def popular_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('popular_films.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_filmsback_", next_prefix="popular_filmsnext_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_filmsnext_"))
async def next(call: types.CallbackQuery):
    with open('popular_films.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_filmsnext_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_filmsback_", next_prefix="popular_filmsnext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_filmsback_"))
async def next(call: types.CallbackQuery):
    with open('popular_films.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_filmsback_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_filmsback_", next_prefix="popular_filmsnext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="popular_series", state="*")
async def popular_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('popular_series.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_seriesback_", next_prefix="popular_seriesnext_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_seriesnext_"))
async def next(call: types.CallbackQuery):
    with open('popular_series.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_seriesnext_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_seriesback_", next_prefix="popular_seriesnext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_seriesback_"))
async def next(call: types.CallbackQuery):
    with open('popular_series.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_seriesback_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_seriesback_", next_prefix="popular_seriesnext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="popular_cartoon", state="*")
async def popular_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('popular_cartoon.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_cartoonback_", next_prefix="popular_cartoonnext_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_cartoonnext_"))
async def next(call: types.CallbackQuery):
    with open('popular_cartoon.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_cartoonnext_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_cartoonback_", next_prefix="popular_cartoonnext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_cartoonback_"))
async def next(call: types.CallbackQuery):
    with open('popular_cartoon.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_cartoonback_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_cartoonback_", next_prefix="popular_cartoonnext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="popular_cartoon_serials", state="*")
async def popular_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('popular_cartoon_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_cartoon_serials_back_", next_prefix="popular_cartoon_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_cartoon_serials_next_"))
async def next(call: types.CallbackQuery):
    with open('popular_cartoon_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_cartoon_serials_next_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_cartoon_serials_back_", next_prefix="popular_cartoon_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_cartoon_serials_back_"))
async def next(call: types.CallbackQuery):
    with open('popular_cartoon_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_cartoon_serials_back_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_cartoon_serials_back_", next_prefix="popular_cartoon_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="popular_anime", state="*")
async def popular_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('popular_anime.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_animeback_", next_prefix="popular_animenext_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_animenext_"))
async def next(call: types.CallbackQuery):
    with open('popular_anime.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_animenext_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_animeback_", next_prefix="popular_animenext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_animeback_"))
async def next(call: types.CallbackQuery):
    with open('popular_anime.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_animeback_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_animeback_", next_prefix="popular_animenext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="popular_anime_serials", state="*")
async def popular_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('popular_anime_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_anime_serials_back_", next_prefix="popular_anime_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_anime_serials_next_"))
async def next(call: types.CallbackQuery):
    with open('popular_anime_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_anime_serials_next_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_anime_serials_back_", next_prefix="popular_anime_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_anime_serials_back_"))
async def next(call: types.CallbackQuery):
    with open('popular_anime_serials.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_anime_serials_back_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_anime_serials_back_", next_prefix="popular_anime_serials_next_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="popular_show", state="*")
async def popular_menu(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    with open('popular_show.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']

    film_data = popular_films[0]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_showback_", next_prefix="popular_shownext_")
    kb = pagination.get_page_keyboard(cur_page=1, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_shownext_"))
async def next(call: types.CallbackQuery):
    with open('popular_show.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_shownext_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_showback_", next_prefix="popular_shownext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("popular_showback_"))
async def next(call: types.CallbackQuery):
    with open('popular_show.json', 'r', encoding="utf-8") as f:
        popular_films = json.load(f)['data']
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [int(i[0]) for i in favorite_films]
    number_film = int(call.data.split('popular_showback_')[1])-1

    film_data = popular_films[number_film]
    film_id = film_data['id']
    poster = film_data['poster']
    name = film_data['name']
    year = film_data['year']
    imdb = film_data["imdb"]
    country = film_data['country']
    type = film_data['type']
    genre = film_data['genre']
    quality = film_data['quality']
    kinopoisk = film_data['kinopoisk']

    pagination = NewsPagination(films=popular_films, width=2, back_prefix="popular_showback_", next_prefix="popular_shownext_")
    kb = pagination.get_page_keyboard(cur_page=call.data, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к меню популярного
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="popular_menu"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория:</b> {type}\n<b>🎦 Жанр:</b> {genre}\n<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="poisk", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTkVu0g.jpg",
        caption='🔍 Вы перешли в раздел <b>«Поиск»</b>, пожалуйста, выберите <b>тип поиска</b>, которым желаете воспользоваться.',
        reply_markup=search,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="categories", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTl7SHX.jpg",
        caption='🔍 Вы перешли в раздел <b>«Поиск по названию»</b>, пожалуйста, выберите <b>категорию</b>, в которой желаете найти <b>видеоматериал</b>.',
        reply_markup=category,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="collections")
async def send(call: types.CallbackQuery):
    with open('collections.json', 'r', encoding="utf-8") as f:
        collections = json.load(f)
    pagination = InlinePagination(button_datas=[(collection_items[1], collection_items[0]) for collection_items in collections['data']], width=2)
    kb = pagination.get_page_keyboard(cur_page=1)
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTl7Lf2.jpg",
        caption='🎞️ Вы перешли в раздел <b>«Подборки»</b>, пожалуйста, выберите <b>подборку</b>, в которой желаете выбрать <b>видеоматериал</b> для просмотра.',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="favorites")
async def send(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    if len(favorite_films) == 0:
        await call.answer('❗ Вы ещё ничего не добавляли в свои закладки..\n\n🎞️ Добавляйте в закладки любимые видеоматериалы и смотрите их в удобное для Вас время!', show_alert=True)
    else:
        film_data = favorite_films[0]
        film_id = film_data[0]
        name = film_data[2]
        poster = film_data[6]
        year = film_data[3]
        genre = film_data[4]
        url = film_data[5]
        type = film_data[7] if len(film_data) > 7 else 'films'
        kinopoisk = film_data[8] if len(film_data) > 8 else None
        imdb = film_data[9] if len(film_data) > 9 else None
        quality = film_data[10] if len(film_data) > 10 else None
        country = film_data[11] if len(film_data) > 11 else ''
        
        type_name = category_list.get(type, type)
        if type_name.startswith('http'):
            type_name = 'Фильмы'
        
        pagination = FavoritesPagination(films=favorite_films, width=2)
        kb = pagination.get_page_keyboard(cur_page=1)
        
        await send_photo_safe(
            chat_id=call.message.chat.id,
            photo_url=poster,
            caption=f'▶️ <b>Название:</b> {name}\n'
                   f'<b>🏅 КП:</b> {kinopoisk if kinopoisk else "None"} | <b>IMDb:</b> {imdb if imdb else "None"}\n'
                   f'<b>🌍 Страна:</b> {country if country else ""}\n'
                   f'<b>📀 Качество:</b> {quality if quality else ""}\n'
                   f'<b>📁 Категория:</b> {type_name}\n'
                   f'<b>🎦 Жанр:</b> {genre}\n'
                   f'<b>🗓️ Год:</b> {year}',
            reply_markup=kb,
            message_id=call.message.message_id
        )

@dp.callback_query_handler(lambda c: c.data.startswith("del_favorite|"))
async def next(call: types.CallbackQuery):
    film_id = call.data.split('|')[1]
    favorites = db.get_favorites(call.message.chat.id)
    favorites_ids = [film[0] for film in favorites]
    if str(film_id) in favorites_ids:
        db.del_favorite(film_id)
        await call.answer('❌ Вы удалили данный видеоматериал из своих закладок!', show_alert=True)
    else:
        await call.answer('❗Данный видеоматериал не находится в ваших закладках!', show_alert=True)

@dp.callback_query_handler(lambda c: c.data.startswith("add_favorite|"))
async def next(call: types.CallbackQuery):
    film_id = call.data.split('|')[1]
    favorites = db.get_favorites(call.message.chat.id)
    favorites_ids = [str(film[0]) for film in favorites]
    if film_id not in favorites_ids:
        film_data = db.get_film_by_id(film_id)
        if len(film_data) == 0:
            params = {"id": film_id}
            film_data = requests.get("https://api1663355922.bhcesh.me/franchise/details?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()
            try:
                genre = film_data['genre'].values()
                genre = ', '.join(genre)
            except KeyError:
                genre = ''
            try:
                kinopoisk = film_data.get("kinopoisk")
            except:
                kinopoisk = None
            try:
                imdb = film_data.get("imdb")
            except:
                imdb = None
            try:
                quality = film_data.get("quality")
            except:
                quality = None
            try:
                country = film_data.get("country")
                if country and isinstance(country, dict):
                    country = ', '.join(country.values())
                else:
                    country = ''
            except:
                country = ''
            data = [film_id, call.message.chat.id, film_data['name'], film_data['year'], genre, film_data["iframe_url"], film_data['poster'], film_data['type'], kinopoisk, imdb, quality, country]
        else:
            film_data = film_data[0]
            data = [film_id, call.message.chat.id, film_data[2], film_data[4], film_data[3], film_data[5], film_data[6], film_data[7], film_data[8] if len(film_data) > 8 else None, film_data[9] if len(film_data) > 9 else None, film_data[10] if len(film_data) > 10 else None, film_data[11] if len(film_data) > 11 else '']
        db.add_favorite(data)
        await call.answer('✅ Данный видеоматериал был успешно добавлен в ваши закладки!', show_alert=True)
    else:
        await call.answer('❗ Данный видеоматериал уже находится в ваших закладках!', show_alert=True)

@dp.callback_query_handler(lambda c: c.data.startswith("favenext_"))
async def next(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    number_film = int(call.data.split('favenext_')[1])-1
    pagination = FavoritesPagination(films=favorite_films, width=2)
    kb = pagination.get_page_keyboard(cur_page=call.data)

    film_data = favorite_films[number_film]
    film_id = film_data[0]
    name = film_data[2]
    poster = film_data[6]
    year = film_data[3]
    genre = film_data[4]
    type = film_data[7] if len(film_data) > 7 else 'films'
    kinopoisk = film_data[8] if len(film_data) > 8 else None
    imdb = film_data[9] if len(film_data) > 9 else None
    quality = film_data[10] if len(film_data) > 10 else None
    country = film_data[11] if len(film_data) > 11 else ''
    
    type_name = category_list.get(type, type)
    if type_name.startswith('http'):
        type_name = 'Фильмы'
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n'
               f'<b>🏅 КП:</b> {kinopoisk if kinopoisk else "None"} | <b>IMDb:</b> {imdb if imdb else "None"}\n'
               f'<b>🌍 Страна:</b> {country if country else ""}\n'
               f'<b>📀 Качество:</b> {quality if quality else ""}\n'
               f'<b>📁 Категория:</b> {type_name}\n'
               f'<b>🎦 Жанр:</b> {genre}\n'
               f'<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("faveback_"))
async def next(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    number_film = int(call.data.split('faveback_')[1])-1
    pagination = FavoritesPagination(films=favorite_films, width=2)
    kb = pagination.get_page_keyboard(cur_page=call.data)

    film_data = favorite_films[number_film]
    film_id = film_data[0]
    name = film_data[2]
    poster = film_data[6]
    year = film_data[3]
    genre = film_data[4]
    type = film_data[7] if len(film_data) > 7 else 'films'
    kinopoisk = film_data[8] if len(film_data) > 8 else None
    imdb = film_data[9] if len(film_data) > 9 else None
    quality = film_data[10] if len(film_data) > 10 else None
    country = film_data[11] if len(film_data) > 11 else ''
    
    type_name = category_list.get(type, type)
    if type_name.startswith('http'):
        type_name = 'Фильмы'
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n'
               f'<b>🏅 КП:</b> {kinopoisk if kinopoisk else "None"} | <b>IMDb:</b> {imdb if imdb else "None"}\n'
               f'<b>🌍 Страна:</b> {country if country else ""}\n'
               f'<b>📀 Качество:</b> {quality if quality else ""}\n'
               f'<b>📁 Категория:</b> {type_name}\n'
               f'<b>🎦 Жанр:</b> {genre}\n'
               f'<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("item_"))
async def next(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [str(i[0]) for i in favorite_films]
    collection_id = call.data.split('item_')[1]
    collections_films = db.get_films(collection_id)
    
    if len(collections_films) == 0:
        await call.answer("😔 В этой подборке пока нет фильмов. Попробуйте позже.", show_alert=True)
        return
    
    collections_films = sorted(collections_films, key=lambda x: int(x[4]) if x[4] and str(x[4]).isdigit() else 0, reverse=True)
    
    film_data = collections_films[0]
    
    film_id = str(film_data[1])
    name = film_data[2]
    poster = film_data[6]
    year = film_data[4]
    genre = film_data[3]
    type = film_data[7] if len(film_data) > 7 else 'films'
    kinopoisk = film_data[8] if len(film_data) > 8 else None
    imdb = film_data[9] if len(film_data) > 9 else None
    quality = film_data[10] if len(film_data) > 10 else None
    country = film_data[11] if len(film_data) > 11 else ''
    
    type_name = category_list.get(type, type)
    if type_name.startswith('http'):
        type_name = 'Фильмы'
    
    pagination = InlinePagination2(films=collections_films, width=2)
    kb = pagination.get_page_keyboard(cur_page=1, collection_id=collection_id, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к выбору подборки
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="collections"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n'
               f'<b>🏅 КП:</b> {kinopoisk if kinopoisk else "None"} | <b>IMDb:</b> {imdb if imdb else "None"}\n'
               f'<b>🌍 Страна:</b> {country if country else ""}\n'
               f'<b>📀 Качество:</b> {quality if quality else ""}\n'
               f'<b>📁 Категория:</b> {type_name}\n'
               f'<b>🎦 Жанр:</b> {genre}\n'
               f'<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("n2_"))
async def next(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [str(i[0]) for i in favorite_films]
    collection_id = call.data.split('n2_')[1].split('_')[0]
    number_film = int(call.data.split('n2_')[1].split('_')[1])-1
    collections_films = db.get_films(collection_id)
    
    if len(collections_films) == 0:
        await call.answer("😔 В этой подборке пока нет фильмов. Попробуйте позже.", show_alert=True)
        return
    
    collections_films = sorted(collections_films, key=lambda x: int(x[4]) if x[4] and str(x[4]).isdigit() else 0, reverse=True)
    
    if number_film >= len(collections_films):
        number_film = 0
    
    film_data = collections_films[number_film]
    film_id = film_data[1]
    name = film_data[2]
    poster = film_data[6]
    year = film_data[4]
    genre = film_data[3]
    type = film_data[7] if len(film_data) > 7 else 'films'
    kinopoisk = film_data[8] if len(film_data) > 8 else None
    imdb = film_data[9] if len(film_data) > 9 else None
    quality = film_data[10] if len(film_data) > 10 else None
    country = film_data[11] if len(film_data) > 11 else ''
    
    type_name = category_list.get(type, type)
    if type_name.startswith('http'):
        type_name = 'Фильмы'
    
    pagination = InlinePagination2(films=collections_films, width=2)
    kb = pagination.get_page_keyboard(cur_page=call.data, collection_id=collection_id, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к выбору подборки
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="collections"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n'
               f'<b>🏅 КП:</b> {kinopoisk if kinopoisk else "None"} | <b>IMDb:</b> {imdb if imdb else "None"}\n'
               f'<b>🌍 Страна:</b> {country if country else ""}\n'
               f'<b>📀 Качество:</b> {quality if quality else ""}\n'
               f'<b>📁 Категория:</b> {type_name}\n'
               f'<b>🎦 Жанр:</b> {genre}\n'
               f'<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("b2_"))
async def back_pag(call: types.CallbackQuery):
    favorite_films = db.get_favorites(call.message.chat.id)
    favorite_ids = [str(i[0]) for i in favorite_films]
    collection_id = call.data.split('b2_')[1].split('_')[0]
    number_film = int(call.data.split('b2_')[1].split('_')[1])-1
    collections_films = db.get_films(collection_id)
    
    if len(collections_films) == 0:
        await call.answer("😔 В этой подборке пока нет фильмов. Попробуйте позже.", show_alert=True)
        return
    
    collections_films = sorted(collections_films, key=lambda x: int(x[4]) if x[4] and str(x[4]).isdigit() else 0, reverse=True)
    
    if number_film >= len(collections_films):
        number_film = 0
    
    film_data = collections_films[number_film]
    film_id = film_data[1]
    name = film_data[2]
    poster = film_data[6]
    year = film_data[4]
    genre = film_data[3]
    type = film_data[7] if len(film_data) > 7 else 'films'
    kinopoisk = film_data[8] if len(film_data) > 8 else None
    imdb = film_data[9] if len(film_data) > 9 else None
    quality = film_data[10] if len(film_data) > 10 else None
    country = film_data[11] if len(film_data) > 11 else ''
    
    type_name = category_list.get(type, type)
    if type_name.startswith('http'):
        type_name = 'Фильмы'
    
    pagination = InlinePagination2(films=collections_films, width=2)
    kb = pagination.get_page_keyboard(cur_page=call.data, collection_id=collection_id, fave_status=film_id in favorite_ids)
    # Добавляем кнопку назад к выбору подборки
    kb.row(InlineKeyboardButton(text="◀️ Назад", callback_data="collections"),
           InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
    
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url=poster,
        caption=f'▶️ <b>Название:</b> {name}\n'
               f'<b>🏅 КП:</b> {kinopoisk if kinopoisk else "None"} | <b>IMDb:</b> {imdb if imdb else "None"}\n'
               f'<b>🌍 Страна:</b> {country if country else ""}\n'
               f'<b>📀 Качество:</b> {quality if quality else ""}\n'
               f'<b>📁 Категория:</b> {type_name}\n'
               f'<b>🎦 Жанр:</b> {genre}\n'
               f'<b>🗓️ Год:</b> {year}',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("n_"))
async def next(call: types.CallbackQuery):
    with open('collections.json', 'r', encoding="utf-8") as f:
        collections = json.load(f)
    pagination = InlinePagination(button_datas=[(collection_items[1], collection_items[0]) for collection_items in collections['data']], width=2)
    kb = pagination.get_page_keyboard(cur_page=call.data)

    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTl7Lf2.jpg",
        caption='🎞️ Вы перешли в раздел <b>«Подборки»</b>, пожалуйста, выберите <b>подборку</b>, в которой желаете выбрать <b>видеоматериал</b> для просмотра.',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(lambda c: c.data.startswith("b_"))
async def back_pag(call: types.CallbackQuery):
    with open('collections.json', 'r', encoding="utf-8") as f:
        collections = json.load(f)
    pagination = InlinePagination(button_datas=[(collection_items[1], collection_items[0]) for collection_items in collections['data']], width=2)
    kb = pagination.get_page_keyboard(cur_page=call.data)

    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTl7Lf2.jpg",
        caption='🎞️ Вы перешли в раздел <b>«Подборки»</b>, пожалуйста, выберите <b>подборку</b>, в которой желаете выбрать <b>видеоматериал</b> для просмотра.',
        reply_markup=kb,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="about", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTlcSHP.jpg",
        caption='🎞️ <b><u>Kunozzz Bot</u></b> — <b>первый онлайн-кинотеатр</b> в Telegram, который предоставляет возможность <b><u>бесплатно</u></b> наслаждаться новинками <b>Российского</b> и <b>зарубежного</b> кинематографа.\n\n💡 <b>Основные возможности бота:</b>\n— Удобный поиск фильмов, сериалов, ТВ-шоу, мультфильмов и т.п. по названию;\n— <b>Подборки</b> видеоматериалов;\n— Функция <b>«Мои закладки»</b>, чтобы любимые фильмы и сериалы были всегда рядом;\n— Удобный плеер;\n— Высокое качество каждого видеоматериала;\n— Ежедневное пополнение новинками кино.',
        reply_markup=about,
        message_id=call.message.message_id
    )

@dp.callback_query_handler(text="contacts", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTlllzg.jpg",
        caption='<b>🔥 Мы всегда рады новым идеям и предложениям, которые будут полезны для нашей площадки!</b>\n\n📌 <i>В случае возникновения жалоб на авторские права обращайтесь на E-mail: <b>kunozzz.official@gmail.com</b></i>',
        reply_markup=contacts,
        message_id=call.message.message_id
    )

@dp.message_handler(commands=['stats'])
async def statistic(message: types.Message):
    if message.from_user.id == admin_id:
        inlinekeyboard_stats = types.InlineKeyboardMarkup()
        inlinekeyboard_stats.add(types.InlineKeyboardButton(text="Общая статистика", callback_data="stat_all"))
        inlinekeyboard_stats.add(types.InlineKeyboardButton(text="Статистика за сутки", callback_data="stat_day"))        
         
        await bot.send_message(
            chat_id=message.chat.id,
            text='👉 В данном разделе собрана вся статистика бота.\n\nВыберите категорию для просмотра:',
            reply_markup=inlinekeyboard_stats
        )
    else:
        await message.answer('❌ Вы не являетесь администратором данного бота.')

    @dp.callback_query_handler(text="stat_all")
    async def send(call: types.CallbackQuery):
        await call.answer()
        with open('users_id.txt') as myfile:
            count = sum(1 for line in myfile)
        await bot.send_message(call.message.chat.id, f'👉 Общее количество пользователей бота: <b>{count}</b>')

    @dp.callback_query_handler(text="stat_day")
    async def send(call: types.CallbackQuery):
        await call.answer()
        today = date.today()
        await bot.send_message(call.message.chat.id, f'👉 Новых пользователей за сутки: <b>{db.get_users_day_reg(today)}</b>')

@dp.message_handler(commands=['all'])
async def send_all(message: types.Message):
    if message.from_user.id == admin_id:
        for user in datausers:
            try:
                await bot.send_message(user, message.text[message.text.find(" "):])
            except:
                print(f'❗[ {user} ] —  нежелательный пользователь.\n\nСоветуем удалить его из базы данных.')
                pass
        await message.answer("✅ Рассылка успешно окончена!\nВсе пользователи бота получили сообщение.")
    else:
        await message.answer('❌ Вы не являетесь администратором данного бота.')

@dp.callback_query_handler(text="search_id", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fEKI82p.png",
        caption='🆔 Пожалуйста, введите и отправьте <b>ID видеоматериала</b> для поиска.\n\n❗<i><b>Важно:</b> указывайте корректный ID, да бы избежать неверную выдачу видеоматериала.</i>',
        reply_markup=go_poisk,
        message_id=call.message.message_id
    )
    await GetUserInfo.us_zapros_video.set()
    await call.answer()
    
@dp.message_handler(state=GetUserInfo.us_zapros_video)
async def handle_text(message: types.Message, state: FSMContext):
    await state.update_data(us_zapros_video=message.text)
    data = await state.get_data()
    params = {"kinopoisk_id": data['us_zapros_video']}
    response = requests.get("https://api1650820663.bhcesh.me/franchise/details?token=43ca406fc21bb2c41b3909543005ddfc", params=params)
    
    if response.status_code != 200:
        error_kb = InlineKeyboardMarkup()
        error_kb.add(InlineKeyboardButton(text="◀️ Назад", callback_data="search_id"),
                    InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
        
        await send_photo_safe(
            chat_id=message.chat.id,
            photo_url="https://iili.io/fY3utLb.jpg",
            caption='😔 Не удалось найти видеоматериал с подобным ID.\n\n❗Введите корректный ID для более точного поиска.',
            reply_markup=error_kb
        )
        await state.finish()
        return
    
    try:
        response_data = response.json()
        
        if 'id' not in response_data or 'name' not in response_data:
            error_kb = InlineKeyboardMarkup()
            error_kb.add(InlineKeyboardButton(text="◀️ Назад", callback_data="search_id"),
                        InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
            
            await send_photo_safe(
                chat_id=message.chat.id,
                photo_url="https://iili.io/fY3utLb.jpg",
                caption='😔 Не удалось найти видеоматериал с подобным ID.\n\n❗Введите корректный ID для более точного поиска.',
                reply_markup=error_kb
            )
            await state.finish()
            return
            
        name = response_data['name']
        film_id = response_data['id']
        poster = response_data.get('poster', '')
        year = response_data.get('year', '')
        
        genre = response_data.get('genre', '')
        if isinstance(genre, dict):
            genre = ', '.join(genre.values())
        else:
            genre = str(genre)
        genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", ''.join(filter(str.isalpha, genre)))
        
        country = response_data.get('country', '')
        if isinstance(country, dict):
            country = ', '.join(country.values())
        
        kinopoisk = response_data.get("kinopoisk")
        imdb = response_data.get("imdb")
        quality = response_data.get("quality")
        type_ = response_data.get('type', '')
        
        favorite_films = db.get_favorites(message.from_user.id)
        favorite_ids = [i[0] for i in favorite_films]
        
        play = types.InlineKeyboardMarkup()
        play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
        play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
        
        if film_id in favorite_ids:
            play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
        else:
            play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
        
        play.add(InlineKeyboardButton(text="◀️ Назад", callback_data="search_id"),
                InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
        
        await send_photo_safe(
            chat_id=message.chat.id,
            photo_url=poster,
            caption=f'▶️ <b>Название:</b> {name}\n'
                   f'<b>🏅 КП:</b> {kinopoisk if kinopoisk else ""} | <b>IMDb:</b> {imdb if imdb else ""}\n'
                   f'<b>🌍 Страна:</b> {country}\n'
                   f'<b>📀 Качество:</b> {quality if quality else ""}\n'
                   f'<b>📁 Категория:</b> {category_list.get(type_, type_)}\n'
                   f'<b>🎦 Жанр:</b> {genre3}\n'
                   f'<b>🗓️ Год:</b> {year}',
            reply_markup=play
        )
        
    except (json.JSONDecodeError, KeyError, IndexError) as e:
        print(f"Ошибка при поиске по ID: {e}")
        
        error_kb = InlineKeyboardMarkup()
        error_kb.add(InlineKeyboardButton(text="◀️ Назад", callback_data="search_id"),
                    InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
        
        await send_photo_safe(
            chat_id=message.chat.id,
            photo_url="https://iili.io/fY3utLb.jpg",
            caption='😔 Не удалось найти видеоматериал с подобным ID.\n\n❗Введите корректный ID для более точного поиска.',
            reply_markup=error_kb
        )
    
    await state.finish()

@dp.callback_query_handler(text="films", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTkj2hQ.jpg",
        caption='🔎 Укажите оригинальное название <b>фильма</b> для поиска.\n\n❗<i><b>Важно:</b> указывайте точное название для корректного поиска.</i>',
        reply_markup=inlinekeyboard2,
        message_id=call.message.message_id
    )
    await GetUserInfo.us_zapros_film.set()
    await call.answer()
    
    @dp.message_handler(state=GetUserInfo.us_zapros_film)
    async def handle_text(message: types.Message, state: FSMContext):
        await state.update_data(us_zapros_film=message.text)
        data = await state.get_data()
        params = {"type": 'films', "name": data['us_zapros_film']}
        response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
        try:
            if str(response).count('activate_time') > 1:
                resultal = '🔍 В нашей базе нашлось несколько <b>фильмов</b> с подобным названием: \n'
                count_films = str(response).count('activate_time')
                for i in range(count_films):
                    resultal += f"\n🔺<b>[ <code>{i}</code> ]</b> {response[i]['name']}"
                    resultal += f" | <b>{response[i]['year']}</b>"
                resultal += '\n\n✍️ Укажите цифру <b>фильма</b>, который вам нужен.'
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url="https://iili.io/fTkj2hQ.jpg",
                    caption=resultal,
                    reply_markup=inlinekeyboard2
                )
                await GetUserInfo.us_zapros_film_number.set()
                
                @dp.message_handler(state=GetUserInfo.us_zapros_film_number)
                async def handle_text(message: types.Message, state: FSMContext):
                    data = await state.get_data()
                    params = {"type": 'films', "name": data['us_zapros_film']}
                    response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
                    name = response[int(message.text)]['name']
                    film_id = response[int(message.text)]['id']
                    poster = response[int(message.text)]['poster']
                    year = response[int(message.text)]['year']
                    genre = str(response[int(message.text)]['genre'])
                    file_merge = filter(str.isalpha, genre)
                    genre2 = "".join(file_merge)
                    genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                    try:
                        country = response[int(message.text)]["country"].values()
                        country = ', '.join(country)
                    except:
                        country = ''
                    url = response[int(message.text)]['iframe_url']
                    try:
                        kinopoisk = response[int(message.text)]["kinopoisk"]
                    except:
                        kinopoisk = None
                    try:
                        imdb = response[int(message.text)]["imdb"]
                    except:
                        imdb = None
                    try:
                        quality = response[int(message.text)]["quality"]
                    except:
                        quality = None
                    type = response[int(message.text)]['type']
                    favorite_films = db.get_favorites(message.from_user.id)
                    favorite_ids = [i[0] for i in favorite_films]
                    play = types.InlineKeyboardMarkup()
                    play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                    play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                    if film_id in favorite_ids:
                        play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                    else:
                        play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                    play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                    
                    await send_photo_safe(
                        chat_id=message.chat.id,
                        photo_url=poster,
                        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                        reply_markup=play
                    )
                    await state.finish()
            else:
                name = response[0]['name']
                poster = response[0]['poster']
                year = response[0]['year']
                film_id = response[0]['id']
                genre = str(response[0]['genre'])
                type = response[0]['type']
                file_merge = filter(str.isalpha, genre)
                genre2 = "".join(file_merge)
                genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                try:
                    country = response[0]["country"].values()
                    country = ', '.join(country)
                except:
                    country = ''
                url = response[0]['iframe_url']
                try:
                    kinopoisk = response[0]["kinopoisk"]
                except:
                    kinopoisk = None
                try:
                    imdb = response[0]["imdb"]
                except:
                    imdb = None
                try:
                    quality = response[0]["quality"]
                except:
                    quality = None
                favorite_films = db.get_favorites(message.from_user.id)
                favorite_ids = [i[0] for i in favorite_films]
                play = types.InlineKeyboardMarkup()
                play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                if film_id in favorite_ids:
                    play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                else:
                    play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                play.add(types.InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url=poster,
                    caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                    reply_markup=play
                )
                await state.finish()
        except:
            await send_photo_safe(
                chat_id=message.chat.id,
                photo_url="https://iili.io/fTec2JS.jpg",
                caption='😔 Не удалось найти <b>фильм</b> с подобным названием.\n\n❗<i>Введите корректное название для более точного поиска.</i>',
                reply_markup=inlinekeyboard2
            )
            await state.finish()

@dp.callback_query_handler(text="serials", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTelECb.jpg",
        caption='🔎 Укажите оригинальное название <b>сериала</b> для поиска.\n\n❗<i><b>Важно:</b> указывайте точное название для корректного поиска.</i>',
        reply_markup=inlinekeyboard3,
        message_id=call.message.message_id
    )
    await GetUserInfo.us_zapros_serial.set()
    await call.answer()
    
    @dp.message_handler(state=GetUserInfo.us_zapros_serial)
    async def handle_text(message: types.Message, state: FSMContext):
        await state.update_data(us_zapros_serial=message.text)
        data = await state.get_data()
        params = {"type": 'serials', "name": data['us_zapros_serial']}
        response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
        try:
            if str(response).count('activate_time') > 1:
                resultal = '🔍 В нашей базе нашлось несколько <b>сериалов</b> с подобным названием: \n'
                count_serials = str(response).count('activate_time')
                for i in range(count_serials):
                    resultal += f"\n🔺<b>[ <code>{i}</code> ]</b> {response[i]['name']}"
                    resultal += f" | <b>{response[i]['year']}</b>"
                resultal += '\n\n✍️ Укажите цифру <b>сериала</b>, который вам нужен.'
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url="https://iili.io/fTelECb.jpg",
                    caption=resultal,
                    reply_markup=inlinekeyboard3
                )
                await GetUserInfo.us_zapros_serial_number.set()
                
                @dp.message_handler(state=GetUserInfo.us_zapros_serial_number)
                async def handle_text(message: types.Message, state: FSMContext):
                    data = await state.get_data()
                    params = {"type": 'serials', "name": data['us_zapros_serial']}
                    response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
                    film_id = response[int(message.text)]['id']
                    name = response[int(message.text)]['name']
                    poster = response[int(message.text)]['poster']
                    year = response[int(message.text)]['year']
                    genre = str(response[int(message.text)]['genre'])
                    file_merge = filter(str.isalpha, genre)
                    genre2 = "".join(file_merge)
                    type = response[int(message.text)]['type']
                    try:
                        country = response[int(message.text)]["country"].values()
                        country = ', '.join(country)
                    except:
                        country = ''
                    genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                    try:
                        kinopoisk = response[int(message.text)]["kinopoisk"]
                    except:
                        kinopoisk = None
                    try:
                        imdb = response[int(message.text)]["imdb"]
                    except:
                        imdb = None
                    try:
                        quality = response[int(message.text)]["quality"]
                    except:
                        quality = None
                    url = response[int(message.text)]['iframe_url']
                    favorite_films = db.get_favorites(message.from_user.id)
                    favorite_ids = [i[0] for i in favorite_films]
                    play = types.InlineKeyboardMarkup()
                    play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                    play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                    if film_id in favorite_ids:
                        play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                    else:
                        play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                    play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                    InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                    
                    await send_photo_safe(
                        chat_id=message.chat.id,
                        photo_url=poster,
                        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                        reply_markup=play
                    )
                    await state.finish()
            else:
                film_id = response[0]['id']
                name = response[0]['name']
                poster = response[0]['poster']
                year = response[0]['year']
                type = response[0]['type']
                try:
                    country = response[0]["country"].values()
                    country = ', '.join(country)
                except:
                    country = ''
                genre = str(response[0]['genre'])
                file_merge = filter(str.isalpha, genre)
                genre2 = "".join(file_merge)
                genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                url = response[0]['iframe_url']
                try:
                    kinopoisk = response[0]["kinopoisk"]
                except:
                    kinopoisk = None
                try:
                    imdb = response[0]["imdb"]
                except:
                    imdb = None
                try:
                    quality = response[0]["quality"]
                except:
                    quality = None
                favorite_films = db.get_favorites(message.from_user.id)
                favorite_ids = [i[0] for i in favorite_films]
                play = types.InlineKeyboardMarkup()
                play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                if film_id in favorite_ids:
                    play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                else:
                    play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url=poster,
                    caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                    reply_markup=play
                )
                await state.finish()
        except:
            await send_photo_safe(
                chat_id=message.chat.id,
                photo_url="https://iili.io/fTec2JS.jpg",
                caption='😔 Не удалось найти <b>сериал</b> с подобным названием.\n\n❗<i>Введите корректное название для более точного поиска.</i>',
                reply_markup=inlinekeyboard3
            )
            await state.finish()

@dp.callback_query_handler(text="anime_films", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTe1Q4f.jpg",
        caption='🔎 Укажите оригинальное название <b>аниме-фильма</b> для поиска.\n\n❗<i><b>Важно:</b> указывайте точное название для корректного поиска.</i>',
        reply_markup=inlinekeyboard4,
        message_id=call.message.message_id
    )
    await GetUserInfo.us_zapros_animefilm.set()
    await call.answer()
    
    @dp.message_handler(state=GetUserInfo.us_zapros_animefilm)
    async def handle_text(message: types.Message, state: FSMContext):
        await state.update_data(us_zapros_animefilm=message.text)
        data = await state.get_data()
        params = {"type": 'anime', "name": data['us_zapros_animefilm']}
        response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
        try:
            if str(response).count('activate_time') > 1:
                resultal = '🔍 В нашей базе нашлось несколько <b>аниме-фильмов</b> с подобным названием: \n'
                count_anime_films = str(response).count('activate_time')
                for i in range(count_anime_films):
                    resultal += f"\n🔺<b>[ <code>{i}</code> ]</b> {response[i]['name']}"
                    resultal += f" | <b>{response[i]['year']}</b>"
                resultal += '\n\n✍️ Укажите цифру <b>аниме-фильма</b>, который вам нужен.'
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url="https://iili.io/fTe1Q4f.jpg",
                    caption=resultal,
                    reply_markup=inlinekeyboard4
                )
                await GetUserInfo.us_zapros_animefilm_number.set()
                
                @dp.message_handler(state=GetUserInfo.us_zapros_animefilm_number)
                async def handle_text(message: types.Message, state: FSMContext):
                    data = await state.get_data()
                    params = {"type": 'anime', "name": data['us_zapros_animefilm']}
                    response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
                    film_id = response[int(message.text)]['id']
                    name = response[int(message.text)]['name']
                    poster = response[int(message.text)]['poster']
                    try:
                        country = response[int(message.text)]["country"].values()
                        country = ', '.join(country)
                    except:
                        country = ''
                    year = response[int(message.text)]['year']
                    genre = str(response[int(message.text)]['genre'])
                    type = response[int(message.text)]['type']
                    file_merge = filter(str.isalpha, genre)
                    genre2 = "".join(file_merge)
                    genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                    try:
                        kinopoisk = response[int(message.text)]["kinopoisk"]
                    except:
                        kinopoisk = None
                    try:
                        imdb = response[int(message.text)]["imdb"]
                    except:
                        imdb = None
                    try:
                        quality = response[int(message.text)]["quality"]
                    except:
                        quality = None
                    url = response[int(message.text)]['iframe_url']
                    favorite_films = db.get_favorites(message.from_user.id)
                    favorite_ids = [i[0] for i in favorite_films]
                    play = types.InlineKeyboardMarkup()
                    play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                    play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                    if film_id in favorite_ids:
                        play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                    else:
                        play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                    play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                    InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                    
                    await send_photo_safe(
                        chat_id=message.chat.id,
                        photo_url=poster,
                        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                        reply_markup=play
                    )
                    await state.finish()
            else:
                film_id = response[0]['id']
                name = response[0]['name']
                poster = response[0]['poster']
                year = response[0]['year']
                genre = str(response[0]['genre'])
                type = response[0]['type']
                try:
                    country = response[0]["country"].values()
                    country = ', '.join(country)
                except:
                    country = ''
                file_merge = filter(str.isalpha, genre)
                genre2 = "".join(file_merge)
                genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                url = response[0]['iframe_url']
                try:
                    kinopoisk = response[0]["kinopoisk"]
                except:
                    kinopoisk = None
                try:
                    imdb = response[0]["imdb"]
                except:
                    imdb = None
                try:
                    quality = response[0]["quality"]
                except:
                    quality = None
                favorite_films = db.get_favorites(message.from_user.id)
                favorite_ids = [i[0] for i in favorite_films]
                play = types.InlineKeyboardMarkup()
                play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                if film_id in favorite_ids:
                    play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                else:
                    play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url=poster,
                    caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                    reply_markup=play
                )
                await state.finish()
        except:
            await send_photo_safe(
                chat_id=message.chat.id,
                photo_url="https://iili.io/fTec2JS.jpg",
                caption='😔 Не удалось найти <b>аниме-фильм</b> с подобным названием.\n\n❗<i>Введите корректное название для более точного поиска.</i>',
                reply_markup=inlinekeyboard4
            )
            await state.finish()

@dp.callback_query_handler(text="cartoon_serials", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTeGigf.jpg",
        caption='🔎 Укажите оригинальное название <b>мультсериала</b> для поиска.\n\n❗<i><b>Важно:</b> указывайте точное название для корректного поиска.</i>',
        reply_markup=inlinekeyboard5,
        message_id=call.message.message_id
    )
    await GetUserInfo.us_zapros_cartoonser.set()
    await call.answer()
    
    @dp.message_handler(state=GetUserInfo.us_zapros_cartoonser)
    async def handle_text(message: types.Message, state: FSMContext):
        await state.update_data(us_zapros_cartoonser=message.text)
        data = await state.get_data()
        params = {"type": 'cartoon-serials', "name": data['us_zapros_cartoonser']}
        response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
        try:
            if str(response).count('activate_time') > 1:
                resultal = '🔍 В нашей базе нашлось несколько <b>мультсериалов</b> с подобным названием: \n'
                count_cartoon_serials = str(response).count('activate_time')
                for i in range(count_cartoon_serials):
                    resultal += f"\n🔺<b>[ <code>{i}</code> ]</b> {response[i]['name']}"
                    resultal += f" | <b>{response[i]['year']}</b>"
                resultal += '\n\n✍️ Укажите цифру <b>мультсериала</b>, который вам нужен.'
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url="https://iili.io/fTeGigf.jpg",
                    caption=resultal,
                    reply_markup=inlinekeyboard5
                )
                await GetUserInfo.us_zapros_cartoonser_number.set()
                
                @dp.message_handler(state=GetUserInfo.us_zapros_cartoonser_number)
                async def handle_text(message: types.Message, state: FSMContext):
                    data = await state.get_data()
                    params = {"type": 'cartoon-serials', "name": data['us_zapros_cartoonser']}
                    response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
                    film_id = response[int(message.text)]['id']
                    name = response[int(message.text)]['name']
                    poster = response[int(message.text)]['poster']
                    try:
                        country = response[int(message.text)]["country"].values()
                        country = ', '.join(country)
                    except:
                        country = ''
                    year = response[int(message.text)]['year']
                    type = response[int(message.text)]['type']
                    genre = str(response[int(message.text)]['genre'])
                    file_merge = filter(str.isalpha, genre)
                    genre2 = "".join(file_merge)
                    genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                    try:
                        kinopoisk = response[int(message.text)]["kinopoisk"]
                    except:
                        kinopoisk = None
                    try:
                        imdb = response[int(message.text)]["imdb"]
                    except:
                        imdb = None
                    try:
                        quality = response[int(message.text)]["quality"]
                    except:
                        quality = None
                    url = response[int(message.text)]['iframe_url']
                    favorite_films = db.get_favorites(message.from_user.id)
                    favorite_ids = [i[0] for i in favorite_films]
                    play = types.InlineKeyboardMarkup()
                    play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                    play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                    if film_id in favorite_ids:
                        play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                    else:
                        play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                    play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                    InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                    
                    await send_photo_safe(
                        chat_id=message.chat.id,
                        photo_url=poster,
                        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                        reply_markup=play
                    )
                    await state.finish()
            else:
                film_id = response[0]['id']
                name = response[0]['name']
                poster = response[0]['poster']
                year = response[0]['year']
                genre = str(response[0]['genre'])
                try:
                    country = response[0]["country"].values()
                    country = ', '.join(country)
                except:
                    country = ''
                type = response[0]['type']
                file_merge = filter(str.isalpha, genre)
                genre2 = "".join(file_merge)
                genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                url = response[0]['iframe_url']
                try:
                    kinopoisk = response[0]["kinopoisk"]
                except:
                    kinopoisk = None
                try:
                    imdb = response[0]["imdb"]
                except:
                    imdb = None
                try:
                    quality = response[0]["quality"]
                except:
                    quality = None
                favorite_films = db.get_favorites(message.from_user.id)
                favorite_ids = [i[0] for i in favorite_films]
                play = types.InlineKeyboardMarkup()
                play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                if film_id in favorite_ids:
                    play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                else:
                    play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url=poster,
                    caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                    reply_markup=play
                )
                await state.finish()
        except Exception as ex:
            print(ex)
            await send_photo_safe(
                chat_id=message.chat.id,
                photo_url="https://iili.io/fTec2JS.jpg",
                caption='😔 Не удалось найти <b>мультсериал</b> с подобным названием.\n\n❗<i>Введите корректное название для более точного поиска.</i>',
                reply_markup=inlinekeyboard5
            )
            await state.finish()

@dp.callback_query_handler(text="cartoon", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTeGrsn.jpg",
        caption='🔎 Укажите оригинальное название <b>мультфильма</b> для поиска.\n\n❗<i><b>Важно:</b> указывайте точное название для корректного поиска.</i>',
        reply_markup=inlinekeyboard6,
        message_id=call.message.message_id
    )
    await GetUserInfo.us_zapros_cartoon.set()
    await call.answer()
    
    @dp.message_handler(state=GetUserInfo.us_zapros_cartoon)
    async def handle_text(message: types.Message, state: FSMContext):
        await state.update_data(us_zapros_cartoon=message.text)
        data = await state.get_data()
        params = {"type": 'cartoon', "name": data['us_zapros_cartoon']}
        response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
        try:
            if str(response).count('activate_time') > 1:
                resultal = '🔍 В нашей базе нашлось несколько <b>мультфильмов</b> с подобным названием: \n'
                count_cartoon = str(response).count('activate_time')
                for i in range(count_cartoon):
                    resultal += f"\n🔺<b>[ <code>{i}</code> ]</b> {response[i]['name']}"
                    resultal += f" | <b>{response[i]['year']}</b>"
                resultal += '\n\n✍️ Укажите цифру <b>мультфильма</b>, который вам нужен.'
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url="https://iili.io/fTeGrsn.jpg",
                    caption=resultal,
                    reply_markup=inlinekeyboard6
                )
                await GetUserInfo.us_zapros_cartoon_number.set()
                
                @dp.message_handler(state=GetUserInfo.us_zapros_cartoon_number)
                async def handle_text(message: types.Message, state: FSMContext):
                    data = await state.get_data()
                    params = {"type": 'cartoon', "name": data['us_zapros_cartoon']}
                    response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
                    film_id = response[int(message.text)]['id']
                    name = response[int(message.text)]['name']
                    poster = response[int(message.text)]['poster']
                    try:
                        country = response[int(message.text)]["country"].values()
                        country = ', '.join(country)
                    except:
                        country = ''
                    type = response[int(message.text)]['type']
                    year = response[int(message.text)]['year']
                    genre = str(response[int(message.text)]['genre'])
                    file_merge = filter(str.isalpha, genre)
                    genre2 = "".join(file_merge)
                    genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                    try:
                        kinopoisk = response[int(message.text)]["kinopoisk"]
                    except:
                        kinopoisk = None
                    try:
                        imdb = response[int(message.text)]["imdb"]
                    except:
                        imdb = None
                    try:
                        quality = response[int(message.text)]["quality"]
                    except:
                        quality = None
                    url = response[int(message.text)]['iframe_url']
                    favorite_films = db.get_favorites(message.from_user.id)
                    favorite_ids = [i[0] for i in favorite_films]
                    play = types.InlineKeyboardMarkup()
                    play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                    play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                    if film_id in favorite_ids:
                        play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                    else:
                        play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                    play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                    InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                    
                    await send_photo_safe(
                        chat_id=message.chat.id,
                        photo_url=poster,
                        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                        reply_markup=play
                    )
                    await state.finish()
            else:
                film_id = response[0]['id']
                name = response[0]['name']
                poster = response[0]['poster']
                year = response[0]['year']
                genre = str(response[0]['genre'])
                try:
                    country = response[0]["country"].values()
                    country = ', '.join(country)
                except:
                    country = ''
                type = response[0]['type']
                file_merge = filter(str.isalpha, genre)
                genre2 = "".join(file_merge)
                genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                url = response[0]['iframe_url']
                try:
                    kinopoisk = response[0]["kinopoisk"]
                except:
                    kinopoisk = None
                try:
                    imdb = response[0]["imdb"]
                except:
                    imdb = None
                try:
                    quality = response[0]["quality"]
                except:
                    quality = None
                favorite_films = db.get_favorites(message.from_user.id)
                favorite_ids = [i[0] for i in favorite_films]
                play = types.InlineKeyboardMarkup()
                play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                if film_id in favorite_ids:
                    play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                else:
                    play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url=poster,
                    caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                    reply_markup=play
                )
                await state.finish()
        except:
            await send_photo_safe(
                chat_id=message.chat.id,
                photo_url="https://iili.io/fTec2JS.jpg",
                caption='😔 Не удалось найти <b>мультфильм</b> с подобным названием.\n\n❗<i>Введите корректное название для более точного поиска.</i>',
                reply_markup=inlinekeyboard6
            )
            await state.finish()

@dp.callback_query_handler(text="anime_serials", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTe1Q4f.jpg",
        caption='🔎 Укажите оригинальное название <b>аниме-сериала</b> для поиска.\n\n❗<i><b>Важно:</b> указывайте точное название для корректного поиска.</i>',
        reply_markup=inlinekeyboard7,
        message_id=call.message.message_id
    )
    await GetUserInfo.us_zapros_animeser.set()
    await call.answer()
    
    @dp.message_handler(state=GetUserInfo.us_zapros_animeser)
    async def handle_text(message: types.Message, state: FSMContext):
        await state.update_data(us_zapros_animeser=message.text)
        data = await state.get_data()
        params = {"type": 'anime-serials', "name": data['us_zapros_animeser']}
        response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
        try:
            if str(response).count('activate_time') > 1:
                resultal = '🔍 В нашей базе нашлось несколько <b>аниме-сериалов</b> с подобным названием: \n'
                count_anime_serials = str(response).count('activate_time')
                for i in range(count_anime_serials):
                    resultal += f"\n🔺<b>[ <code>{i}</code> ]</b> {response[i]['name']}"
                    resultal += f" | <b>{response[i]['year']}</b>"
                resultal += '\n\n✍️ Укажите цифру <b>аниме-сериала</b>, который вам нужен.'
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url="https://iili.io/fTe1Q4f.jpg",
                    caption=resultal,
                    reply_markup=inlinekeyboard7
                )
                await GetUserInfo.us_zapros_animeser_number.set()
                
                @dp.message_handler(state=GetUserInfo.us_zapros_animeser_number)
                async def handle_text(message: types.Message, state: FSMContext):
                    data = await state.get_data()
                    params = {"type": 'anime-serials', "name": data['us_zapros_animeser']}
                    response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
                    film_id = response[int(message.text)]['id']
                    name = response[int(message.text)]['name']
                    try:
                        country = response[int(message.text)]["country"].values()
                        country = ', '.join(country)
                    except:
                        country = ''
                    type = response[int(message.text)]['type']
                    poster = response[int(message.text)]['poster']
                    year = response[int(message.text)]['year']
                    genre = str(response[int(message.text)]['genre'])
                    file_merge = filter(str.isalpha, genre)
                    genre2 = "".join(file_merge)
                    genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                    try:
                        kinopoisk = response[int(message.text)]["kinopoisk"]
                    except:
                        kinopoisk = None
                    try:
                        imdb = response[int(message.text)]["imdb"]
                    except:
                        imdb = None
                    try:
                        quality = response[int(message.text)]["quality"]
                    except:
                        quality = None
                    url = response[int(message.text)]['iframe_url']
                    favorite_films = db.get_favorites(message.from_user.id)
                    favorite_ids = [i[0] for i in favorite_films]
                    play = types.InlineKeyboardMarkup()
                    play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                    play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                    if film_id in favorite_ids:
                        play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                    else:
                        play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                    play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                    InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                    
                    await send_photo_safe(
                        chat_id=message.chat.id,
                        photo_url=poster,
                        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                        reply_markup=play
                    )
                    await state.finish()
            else:
                film_id = response[0]['id']
                name = response[0]['name']
                poster = response[0]['poster']
                year = response[0]['year']
                genre = str(response[0]['genre'])
                try:
                    country = response[0]["country"].values()
                    country = ', '.join(country)
                except:
                    country = ''
                file_merge = filter(str.isalpha, genre)
                type = response[0]['type']
                genre2 = "".join(file_merge)
                genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                url = response[0]['iframe_url']
                try:
                    kinopoisk = response[0]["kinopoisk"]
                except:
                    kinopoisk = None
                try:
                    imdb = response[0]["imdb"]
                except:
                    imdb = None
                try:
                    quality = response[0]["quality"]
                except:
                    quality = None
                favorite_films = db.get_favorites(message.from_user.id)
                favorite_ids = [i[0] for i in favorite_films]
                play = types.InlineKeyboardMarkup()
                play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                if film_id in favorite_ids:
                    play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                else:
                    play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url=poster,
                    caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                    reply_markup=play
                )
                await state.finish()
        except:
            await send_photo_safe(
                chat_id=message.chat.id,
                photo_url="https://iili.io/fTec2JS.jpg",
                caption='😔 Не удалось найти <b>аниме-сериал</b> с подобным названием.\n\n❗<i>Введите корректное название для более точного поиска.</i>',
                reply_markup=inlinekeyboard7
            )
            await state.finish()

@dp.callback_query_handler(text="tv", state="*")
async def send(call: types.CallbackQuery):
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTeGbz7.jpg",
        caption='🔎 Укажите оригинальное название <b>ТВ-шоу</b> для поиска.\n\n❗<i><b>Важно:</b> указывайте точное название для корректного поиска.</i>',
        reply_markup=inlinekeyboard8,
        message_id=call.message.message_id
    )
    await GetUserInfo.us_zapros_tv.set()
    await call.answer()
    
    @dp.message_handler(state=GetUserInfo.us_zapros_tv)
    async def handle_text(message: types.Message, state: FSMContext):
        await state.update_data(us_zapros_tv=message.text)
        data = await state.get_data()
        params = {"type": 'show', "name": data['us_zapros_tv']}
        response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
        try:
            if str(response).count('activate_time') > 1:
                resultal = '🔍 В нашей базе нашлось несколько <b>ТВ-Шоу</b> с подобным названием: \n'
                count_tv = str(response).count('activate_time')
                for i in range(count_tv):
                    resultal += f"\n🔺<b>[ <code>{i}</code> ]</b> {response[i]['name']}"
                    resultal += f" | <b>{response[i]['year']}</b>"
                resultal += '\n\n✍️ Укажите цифру <b>ТВ-Шоу</b>, который вам нужен.'
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url="https://iili.io/fTeGbz7.jpg",
                    caption=resultal,
                    reply_markup=inlinekeyboard8
                )
                await GetUserInfo.us_zapros_tv_number.set()
                
                @dp.message_handler(state=GetUserInfo.us_zapros_tv_number)
                async def handle_text(message: types.Message, state: FSMContext):
                    data = await state.get_data()
                    params = {"type": 'show', "name": data['us_zapros_tv']}
                    response = requests.get("https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc", params=params).json()['results']
                    film_id = response[int(message.text)]['id']
                    name = response[int(message.text)]['name']
                    try:
                        country = response[int(message.text)]["country"].values()
                        country = ', '.join(country)
                    except:
                        country = ''
                    poster = response[int(message.text)]['poster']
                    year = response[int(message.text)]['year']
                    genre = str(response[int(message.text)]['genre'])
                    type = response[int(message.text)]['type']
                    file_merge = filter(str.isalpha, genre)
                    genre2 = "".join(file_merge)
                    genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                    try:
                        kinopoisk = response[int(message.text)]["kinopoisk"]
                    except:
                        kinopoisk = None
                    try:
                        imdb = response[int(message.text)]["imdb"]
                    except:
                        imdb = None
                    try:
                        quality = response[int(message.text)]["quality"]
                    except:
                        quality = None
                    url = response[int(message.text)]['iframe_url']
                    favorite_films = db.get_favorites(message.from_user.id)
                    favorite_ids = [i[0] for i in favorite_films]
                    play = types.InlineKeyboardMarkup()
                    play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                    play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                    if film_id in favorite_ids:
                        play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                    else:
                        play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                    play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                    InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                    
                    await send_photo_safe(
                        chat_id=message.chat.id,
                        photo_url=poster,
                        caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                        reply_markup=play
                    )
                    await state.finish()
            else:
                film_id = response[0]['id']
                name = response[0]['name']
                poster = response[0]['poster']
                year = response[0]['year']
                genre = str(response[0]['genre'])
                try:
                    country = response[0]["country"].values()
                    country = ', '.join(country)
                except:
                    country = ''
                type = response[0]['type']
                file_merge = filter(str.isalpha, genre)
                genre2 = "".join(file_merge)
                genre3 = re.sub(r"(\w)([А-Я])", r"\1, \2", genre2)
                url = response[0]['iframe_url']
                try:
                    kinopoisk = response[0]["kinopoisk"]
                except:
                    kinopoisk = None
                try:
                    imdb = response[0]["imdb"]
                except:
                    imdb = None
                try:
                    quality = response[0]["quality"]
                except:
                    quality = None
                favorite_films = db.get_favorites(message.from_user.id)
                favorite_ids = [i[0] for i in favorite_films]
                play = types.InlineKeyboardMarkup()
                play.add(types.InlineKeyboardButton(text="😍 Смотреть онлайн", url=f'{PLAY_URL}{film_id}'))
                play.add(types.InlineKeyboardButton(text="🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}'))
                if film_id in favorite_ids:
                    play.row(InlineKeyboardButton(text="❌ Удалить из закладок", callback_data=f'del_favorite|{film_id}'))
                else:
                    play.row(InlineKeyboardButton(text="➕ Добавить в закладки", callback_data=f'add_favorite|{film_id}'))
                play.add(InlineKeyboardButton(text="◀️ Категории", callback_data="categories"),
                InlineKeyboardButton(text="🏠 Меню", callback_data="back"))
                
                await send_photo_safe(
                    chat_id=message.chat.id,
                    photo_url=poster,
                    caption=f'▶️ <b>Название:</b> {name}\n<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n<b>🌍 Страна:</b> {country}\n<b>📀 Качество:</b> {quality}\n<b>📁 Категория: </b> {category_list[type]}\n<b>🎦 Жанр:</b> {genre3}\n<b>🗓️ Год:</b> {year}',
                    reply_markup=play
                )
                await state.finish()
        except:
            await send_photo_safe(
                chat_id=message.chat.id,
                photo_url="https://iili.io/fTec2JS.jpg",
                caption='😔 Не удалось найти <b>ТВ-Шоу</b> с подобным названием.\n\n❗<i>Введите корректное название для более точного поиска.</i>',
                reply_markup=inlinekeyboard8
            )
            await state.finish()

@dp.callback_query_handler(text="back", state="*")
async def back(call: types.CallbackQuery, state: FSMContext):
    await state.finish()
    await send_photo_safe(
        chat_id=call.message.chat.id,
        photo_url="https://iili.io/fTl5DZv.jpg",
        caption='🏠 Вы вернулись в <b>главное меню</b>.\n\n🎦 Здесь вы можете выбрать <b>раздел</b>, в котором желаете найти или выбрать видеоматериал для просмотра.',
        reply_markup=inlinekeyboard,
        message_id=call.message.message_id
    )

@dp.inline_handler()
async def inline_search(query: types.InlineQuery):
    search_term = query.query.strip()
    results = []

    try:
        if search_term:
            api_url = f'https://api1650820663.bhcesh.me/list?token=43ca406fc21bb2c41b3909543005ddfc&name={search_term}&limit=20'
            response = requests.get(api_url).json()

            if 'results' in response and len(response['results']) > 0:
                for item in response['results']:

                    film_id = item['id']
                    name = item['name']
                    poster = item['poster']
                    year = item['year']
                    type_name = category_list.get(item['type'], item['type'])

                    try:
                        genre = ', '.join(item['genre'].values())
                    except:
                        genre = ''

                    kinopoisk = item.get("kinopoisk")
                    imdb = item.get("imdb")

                    try:
                        country = ', '.join(item["country"].values())
                    except:
                        country = ''

                    quality = item.get("quality")

                    description = f"{type_name}\n{genre}"

                    preview = f'<a href="{poster}">&#8205;</a>'

                    message_text = preview + (
                        f'<b>▶️ Название:</b> {name}\n'
                        f'<b>🏅 КП:</b> {kinopoisk} | <b>IMDb:</b> {imdb}\n'
                        f'<b>🌍 Страна:</b> {country}\n'
                        f'<b>📀 Качество:</b> {quality}\n'
                        f'<b>📁 Категория:</b> {type_name}\n'
                        f'<b>🎦 Жанр:</b> {genre}\n'
                        f'<b>🗓️ Год:</b> {year}'
                    )

                    result = types.InlineQueryResultArticle(
                        id=str(film_id),
                        title=f"{name} | {year}",
                        description=description,
                        thumb_url=poster,
                        input_message_content=types.InputTextMessageContent(
                            message_text=message_text,
                            parse_mode='HTML'
                        ),
                        reply_markup=InlineKeyboardMarkup().add(
                            InlineKeyboardButton("😍 Смотреть", url=f'{PLAY_URL}{film_id}'),
                            InlineKeyboardButton("🎞️ Трейлер", url=f'{TRAILER_URL}{film_id}')
                        )
                    )

                    results.append(result)

            else:
                results.append(
                    types.InlineQueryResultArticle(
                        id='not_found',
                        title="Ничего не найдено",
                        description=f'Нет результатов для «{search_term}»',
                        input_message_content=types.InputTextMessageContent(
                            message_text=f'К сожалению, по запросу «{search_term}» ничего не найдено 😔',
                            parse_mode='HTML'
                        )
                    )
                )

        await query.answer(results, cache_time=1, is_personal=True)

    except Exception as e:
        print("Ошибка inline:", e)
        await query.answer([
            types.InlineQueryResultArticle(
                id='error',
                title="Ошибка",
                description="Произошла ошибка. Попробуйте позже.",
                input_message_content=types.InputTextMessageContent(
                    message_text="Произошла ошибка при выполнении поиска 😔",
                    parse_mode='HTML'
                )
            )
        ], cache_time=1, is_personal=True)

async def on_startup(dp: Dispatcher):
    print('~~~ Bot успешно запущен! ~~~')
    await bot.send_message(chat_id=admin_id, text='🚀 <b>Ваш Bot</b> успешно запущен!\nДля запуска бота введите <b>/start</b>\nПосмотреть статистику <b>/stats</b>\nСделать рассылку <b>/all и Ваш текст</b>\n<b>Бот сделан пользователем @H1zol.</b>')
    scheduler.add_job(update_news_films, 'cron', hour=11, minute=16)
    scheduler.add_job(update_news_serials, 'cron', hour=12, minute=29)
    scheduler.add_job(update_news_show, 'cron', hour=13, minute=18)
    scheduler.add_job(update_popular, 'cron', hour=1, minute=10)
    scheduler.add_job(update_popular_mult, 'cron', hour=2, minute=30)
    scheduler.add_job(update_popular_anime, 'cron', hour=3, minute=50)
    scheduler.add_job(update_popular_show, 'cron', hour=4, minute=40)
    scheduler.add_job(update_collections_films, 'cron', hour=5, minute=10)
    scheduler.add_job(update_collections, 'cron', hour=23, minute=40)

if __name__ == "__main__":
    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
    scheduler.start()
    executor.start_polling(dp, on_startup=on_startup)