# db.py — универсальная версия для твоей базы
import sqlite3
from typing import List, Tuple, Optional

class Sqliter:
    def __init__(self, db_name: str):
        self.db = sqlite3.connect(db_name, check_same_thread=False)
        self.cursor = self.db.cursor()
        # Обновляем структуру (добавляем опциональные новые колонки, если нужно)
        self.update_database_structure()

    def _get_table_columns(self, table: str) -> List[str]:
        self.cursor.execute(f"PRAGMA table_info({table})")
        rows = self.cursor.fetchall()
        return [r[1] for r in rows]

    def _film_id_column(self) -> str:
        """Возвращает имя колонки, используемой как идентификатор фильма в collections_films.
        Если есть 'film_id' — вернёт её, иначе 'id' (как в твоей базе)."""
        cols = self._get_table_columns('collections_films')
        if 'film_id' in cols:
            return 'film_id'
        if 'id' in cols:
            return 'id'
        # fallback на rowid, но лучше иметь явную колонку
        return 'rowid'

    def update_database_structure(self):
        """Создаёт таблицы, если их нет, и добавляет недостающие опциональные колонки.
        Не пересоздаёт существующие таблицы — работает аккуратно с уже заполненной базой."""
        # Создаем базовые таблицы, если их нет. Эти CREATE TABLE сработают только если таблицы отсутствуют.
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                user_name TEXT,
                user_register TEXT
            )
        ''')

        # Таблица collections_films: старая версия бота могла содержать film_id, а твоя — id.
        # Создадим таблицу с полем film_id (если таблицы нет). Если таблица уже есть — мы не меняем порядок колонок.
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS collections_films (
                id INTEGER PRIMARY KEY,
                collection_id INTEGER,
                film_id INTEGER,
                name TEXT,
                genre TEXT,
                date TEXT,
                url TEXT,
                poster TEXT,
                type TEXT
            )
        ''')

        # Таблица favorites: создаём если нет (в существующей базе может быть другая структура, но SELECT всё равно работает)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                film_id INTEGER,
                user_id INTEGER,
                name TEXT,
                date TEXT,
                genre TEXT,
                url TEXT,
                poster TEXT,
                type TEXT
            )
        ''')

        # Опциональные колонки, которые хотим добавить, если их нет
        tables = ['collections_films', 'favorites']
        columns_to_add = [
            ('kinopoisk', 'TEXT'),
            ('imdb', 'TEXT'),
            ('quality', 'TEXT'),
            ('country', 'TEXT')
        ]

        for table in tables:
            try:
                cols = self._get_table_columns(table)
                for column_name, column_type in columns_to_add:
                    if column_name not in cols:
                        self.cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column_name} {column_type}")
                        print(f"[DB] Добавлен столбец {column_name} в таблицу {table}")
            except Exception as e:
                print(f"[DB] Ошибка при обновлении структуры таблицы {table}: {e}")

        self.db.commit()

    def db_table_val(self, user_id: int, user_name: Optional[str], user_register: str):
        self.cursor.execute('INSERT INTO users (user_id, user_name, user_register) VALUES (?, ?, ?)', (user_id, user_name, user_register))
        self.db.commit()

    def update_domain(self, domain: str):
        # Обновляет iframe URL у всех фильмов/закладок — аккуратно использует имя колонки id/film_id
        self.cursor.execute("SELECT * FROM collections_films")
        collections_films = self.cursor.fetchall()
        # выявляем колонку URL и колонку идентификатора
        cols = self._get_table_columns('collections_films')
        try:
            url_index = cols.index('url')
        except ValueError:
            url_index = None
        film_id_col = self._film_id_column()
        id_index = cols.index(film_id_col) if film_id_col in cols else None

        data = []
        if url_index is not None and id_index is not None:
            for row in collections_films:
                url_val = row[url_index] or ''
                if url_val and '/embed/' in url_val and not url_val.startswith(domain):
                    # берём часть после /embed/
                    try:
                        domain_url_l = url_val.split('/embed/')[1]
                        data.append((row[id_index], domain + '/embed/' + domain_url_l))
                    except Exception:
                        continue
        # убираем дубли
        data = list({(d[0], d[1]) for d in data})
        for film_id, new_url in data:
            self.update_iframe_url(film_id, new_url)

        # favorites
        self.cursor.execute("SELECT * FROM favorites")
        favorite_films = self.cursor.fetchall()
        cols_fav = self._get_table_columns('favorites')
        try:
            url_index_f = cols_fav.index('url')
        except ValueError:
            url_index_f = None
        try:
            film_id_index_f = cols_fav.index('film_id')
        except ValueError:
            film_id_index_f = None

        data2 = []
        if url_index_f is not None and film_id_index_f is not None:
            for row in favorite_films:
                url_val = row[url_index_f] or ''
                if url_val and '/embed/' in url_val and not url_val.startswith(domain):
                    try:
                        domain_url_l = url_val.split('/embed/')[1]
                        data2.append((row[film_id_index_f], domain + '/embed/' + domain_url_l))
                    except Exception:
                        continue
        data2 = list({(d[0], d[1]) for d in data2})
        for film_id, new_url in data2:
            self.update_favorite_url(film_id, new_url)

    def update_iframe_url(self, film_id, domain_url):
        film_col = self._film_id_column()
        # Поддержка двух вариантов: если колонка называется film_id — используем её, иначе id
        self.cursor.execute(f"UPDATE collections_films SET url = ? WHERE {film_col} = ?", (domain_url, film_id))
        self.db.commit()

    def update_favorite_url(self, film_id, domain_url):
        # favorites ожидает колонку film_id
        cols = self._get_table_columns('favorites')
        if 'film_id' in cols:
            self.cursor.execute("UPDATE favorites SET url = ? WHERE film_id = ?", (domain_url, film_id))
            self.db.commit()
        else:
            # если в favorites другой порядок колонок — попытаемся найти колонку, где хранится id (user_id vs film_id)
            # ничего не делаем, чтобы не испортить данные
            print('[DB] В favorites нет колонки film_id — пропускаем update_favorite_url')

    def get_films(self, collection_id: int) -> List[Tuple]:
        self.cursor.execute("SELECT * FROM collections_films WHERE collection_id = ?", (collection_id,))
        return self.cursor.fetchall()

    def get_film_by_id(self, film_id: int) -> List[Tuple]:
        film_col = self._film_id_column()
        self.cursor.execute(f"SELECT * FROM collections_films WHERE {film_col} = ?", (film_id,))
        return self.cursor.fetchall()

    def add_film(self, data: List):
        """Добавляет фильм — гибко сопоставляет входной список с реальными колонками таблицы.
        Ожидаемый порядок входных данных (как в main.py):
        [collection_id, film_id, name, genre, date, url, poster, type, kinopoisk, imdb, quality, country]
        Но если в таблице нет каких-то колонок — они будут пропущены.
        """
        table_cols = self._get_table_columns('collections_films')
        # входные ключи в том же порядке, что и в main.py
        incoming_keys = ['collection_id', 'film_id', 'name', 'genre', 'date', 'url', 'poster', 'type', 'kinopoisk', 'imdb', 'quality', 'country']
        # составляем словарь
        values_map = {}
        for idx, key in enumerate(incoming_keys):
            try:
                values_map[key] = data[idx]
            except IndexError:
                values_map[key] = None
        # если таблица использует колонку 'id' как идентификатор вместо 'film_id', пометим это
        if 'film_id' not in table_cols and 'id' in table_cols:
            # будем вставлять значение film_id во column 'id'
            values_map['id'] = values_map.get('film_id')

        # формируем список колонок для вставки — берем только те, которые есть в таблице
        insert_cols = [c for c in table_cols if c in values_map and c != 'rowid']
        if not insert_cols:
            raise RuntimeError('No matching columns found in collections_films for insertion')

        placeholders = ','.join(['?'] * len(insert_cols))
        cols_sql = ','.join(insert_cols)
        insert_vals = tuple(values_map[col] for col in insert_cols)

        sql = f"INSERT INTO collections_films ({cols_sql}) VALUES ({placeholders})"
        self.cursor.execute(sql, insert_vals)
        self.db.commit()

    def get_users_day_reg(self, date_val):
        self.cursor.execute("SELECT user_id FROM users WHERE user_register = ?", (date_val,))
        result = self.cursor.fetchall()
        return len(result)

    def get_favorites(self, user_id: int):
        # Возвращаем все записи favorites для пользователя
        # Код в main.py ожидает, что 0-й столбец в выборке — film_id
        self.cursor.execute("SELECT * FROM favorites WHERE user_id = ?", (user_id,))
        return self.cursor.fetchall()

    def add_favorite(self, data: List):
        # Вставка закладки — ожидаем вход в таком же порядке, как и в главном коде
        # incoming: (film_id, user_id, name, date, genre, url, poster, type, kinopoisk, imdb, quality, country)
        table_cols = self._get_table_columns('favorites')
        incoming_keys = ['film_id', 'user_id', 'name', 'date', 'genre', 'url', 'poster', 'type', 'kinopoisk', 'imdb', 'quality', 'country']
        values_map = {}
        for idx, key in enumerate(incoming_keys):
            try:
                values_map[key] = data[idx]
            except IndexError:
                values_map[key] = None

        insert_cols = [c for c in table_cols if c in values_map and c != 'rowid']
        if not insert_cols:
            raise RuntimeError('No matching columns found in favorites for insertion')

        placeholders = ','.join(['?'] * len(insert_cols))
        cols_sql = ','.join(insert_cols)
        insert_vals = tuple(values_map[col] for col in insert_cols)

        sql = f"INSERT INTO favorites ({cols_sql}) VALUES ({placeholders})"
        self.cursor.execute(sql, insert_vals)
        self.db.commit()

    def del_favorite(self, film_id):
        cols = self._get_table_columns('favorites')
        if 'film_id' in cols:
            self.cursor.execute('DELETE FROM favorites WHERE film_id = ?', (film_id,))
        else:
            # если нет film_id — ничего не делаем
            print('[DB] favorites table has no film_id column — cannot delete by film_id')
        self.db.commit()