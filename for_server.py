import bz2

import psycopg2
from psycopg2 import errors
import os
import json


def connection_on_postgres():
    try:
        path = os.path.join(os.getcwd(), "setserver.txt")
        with open(f'{path}') as file:
            lines = json.load(file)
            file.close()
        connection = psycopg2.connect(
            database=lines['database'],
            user=lines['user'],
            password=lines['password'],
            host=lines['host'],
            port=lines['port'],
        )
        return connection
    except psycopg2.OperationalError:
        print('Нет подключения к БД! Проверьте данные для подключения в файле setserver.txt')


def connect_to_table_confirmed_terminal_list_and_check(value):
    try:
        connection = connection_on_postgres()
        try:
            cursor = connection.cursor()
            print('Считываем данные из таблицы...!')
            cursor.execute(f"SELECT EXISTS (SELECT * FROM public.confirmed_terminal_list WHERE terminal = '{value}') ")
            check = cursor.fetchone()
            check = check[0]
            if check:
                print(f'Терминал {value} в базе разрешенных обнаружен!')
            else:
                print(f'Терминал {value} в базе разрешенных не обнаружен!')
            return check
        except psycopg2.errors.DuplicateTable:
            print(f'Ошибка считывания данных из таблицы!')
        connection.commit()
        connection.close()
    except AttributeError:
        print('Нет подключения к БД! Проверьте данные для подключения в файле setserver.txt')


def connect_to_table_terminal_log_and_write(id_terminal, status_on_base, status_on_wialon, status_on_time):
    try:
        connection = connection_on_postgres()
        try:
            cursor = connection.cursor()
            print('Заносим данные в таблицу...!')
            cursor.execute(f"INSERT INTO public.terminal_log "
                           f"(id_terminal, availability_on_base, availability_on_wialon, time)"
                           f" VALUES "
                           f"('{id_terminal}', '{status_on_base}', '{status_on_wialon}', '{status_on_time}')")
        except psycopg2.errors.UniqueViolation:
            print(f'Данный терминал уже занесён в базу!')
        connection.commit()
        connection.close()
    except AttributeError:
        print('Нет подключения к БД! Проверьте данные для подключения в файле setserver.txt')


def connect_to_table_terminal_log_and_check(value):
    try:
        connection = connection_on_postgres()
        try:
            cursor = connection.cursor()
            print('Считываем данные из таблицы...!')
            cursor.execute(f"SELECT EXISTS (SELECT * FROM public.terminal_log WHERE id_terminal = '{value}') ")
            check = cursor.fetchone()
            check = check[0]
            if check:
                print(f'Терминал {value} в базе логов обнаружен!')
            else:
                print(f'Терминал {value} в базе логов не обнаружен!')
            return check
        except psycopg2.errors.DuplicateTable:
            print(f'Ошибка считывания данных из таблицы!')
        connection.commit()
        connection.close()
    except AttributeError:
        print('Нет подключения к БД! Проверьте данные для подключения в файле setserver.txt')


def insert_message(id_terminal, status_on_base, status_on_wialon):
    try:
        connection = connection_on_postgres()
        try:
            cursor = connection.cursor()
            print('Заносим данные в таблицу...!')
            cursor.execute(f"UPDATE public.terminal_log "
                           f"SET "
                           f"(availability_on_base, availability_on_wialon)=('{status_on_base}', '{status_on_wialon}')"
                           f"WHERE id_terminal='{id_terminal}'")
            if status_on_base and status_on_wialon:
                cursor.execute(f"DELETE FROM public.terminal_log WHERE id_terminal='{id_terminal}'")
        except psycopg2.errors.UniqueViolation:
            print(f'Данное значение уже занесено в базу!')
        connection.commit()
        connection.close()
    except AttributeError:
        print('Нет подключения к БД! Проверьте данные для подключения в файле setserver.txt')


def api_key():
    try:
        connection = connection_on_postgres()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM public.api_key")
            result = cursor.fetchall()
            token = str(result[0][0])
            return token
        except psycopg2.errors.DuplicateTable:
            print(f'Ошибка считывания данных из таблицы!')
        connection.commit()
        connection.close()
    except AttributeError:
        print('Нет подключения к БД! Проверьте данные для подключения в файле setserver.txt')


def api_key_status(status_key):
    try:
        connection = connection_on_postgres()
        try:
            cursor = connection.cursor()
            print('Обновляем статус апи ключа...!')
            cursor.execute(f"UPDATE public.api_key "
                           f"SET "
                           f"status='{status_key}'"
                           f"WHERE api_key='{api_key()}'")
        except psycopg2.errors.UniqueViolation:
            print(f'Статус по ключу не изменился!')
        connection.commit()
        connection.close()
    except AttributeError:
        print('Нет подключения к БД! Проверьте данные для подключения в файле setserver.txt')


def archiving_file(value, filename_in, filename_out):
    if value == 'compress':
        #Compress
        with open(filename_in, mode="rb") as fin:
            data = fin.read()
            with bz2.open(filename_out, "wb") as compress:
                compress.write(data)
    elif value == 'decompress':
        # Decompress
        with bz2.open(filename_out, "rb") as fin:
            data = fin.read()
            with open(filename_in, "wb") as decompress:
                decompress.write(data)
