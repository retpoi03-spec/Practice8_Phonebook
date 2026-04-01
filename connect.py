import psycopg2
from config import load_config

def get_connection():
    config = load_config() # 1. Загружаем наши логин/пароль/имя БД
    try:
        # 2. Пытаемся подключиться
        conn = psycopg2.connect(**config) 
        return conn # 3. Если успешно — возвращаем объект соединения
    except psycopg2.DatabaseError as error:
        # Если пароль неверный или база выключена — программа не упадет, а выдаст текст ошибки
        print(f"Ошибка подключения: {error}")
        return None