import glob
import shutil
import time
import os
import io
import datetime
import csv
from time import sleep
from for_server import connect_to_table_confirmed_terminal_list_and_check, connect_to_table_terminal_log_and_write, \
    connect_to_table_terminal_log_and_check, insert_message, archiving_file
from parameters_math import number_conversion
from description import search_parameters
from request_wialon import login_logout

terminals_id = {}


def start_convert():
    """
    Считывание всех файлов csv из папки Files to convert
    Если папка Files to convert пустая - ждем 15 сек и проверяем снова
    Для каждого файла csv расшифровка и создание файлов wln в папке Source
    Затирание считанного файла csv
    После проверки всей папки Files to convert - вызов функции на отправку данных
    """
    # Настраиваемые параметры:
    # Отправка на виалон
    request = True
    # Удаление файла wln (не используется)
    delete = False
    # Удаление файла csv
    delete_source = True
    # Таймер задержки
    sleeping = 15
    filename_list = glob.glob('D:\Port files\Files to convert\RTTOW*.bz2')
    start_time = time.time()
    count_files = 0
    print(f'Обнаружено файлов: {len(filename_list)}')
    if len(filename_list) == 0:
        print(f'Задержка {sleeping} сек...')
        sleep(sleeping)
    for filename in filename_list:
        split_port_name = filename.split("-")
        try:
            os.makedirs(f'D:/Back up/{split_port_name[1]}/{split_port_name[2]}')
        except FileExistsError:
            pass
        path = f'D:/Back up/{split_port_name[1]}/{split_port_name[2]}'
        local_path = filename.split("\\")[3]
        shutil.copyfile(filename, f'{path}/{local_path}')
        archiving_file('decompress', f"{str(filename[:-3])+'csv'}", filename)
        os.remove(filename)
        count_files += 1
        print(f'\n{count_files}. Обработка файла {filename}...')
        read_file(filename[:-3]+'csv', delete_source)
    # send_data(request)
    stop_time = time.time()
    print(f'\nВсе данные считаны и сконвертированы!'
          f'\nВремя выполнения программы: {int(stop_time) - int(start_time)} сек')


def send_data(request):
    status_wialon = False
    filename_list = glob.glob('D:\Sources\*.wln')
    for file in filename_list:
        print(f'Проверяю файл {file} для отправки')
        terminal = file.split('\\')[2].split('.')[0]
        status_base = connect_to_table_confirmed_terminal_list_and_check(terminal)
        if status_base:
            status_wialon = login_logout(terminal)
        if request and status_base and status_wialon:
            delete_file(terminal)
            insert_message(terminal, status_base, status_wialon)
        else:
            ctime = datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            if not connect_to_table_terminal_log_and_check(terminal):
                connect_to_table_terminal_log_and_write(terminal, status_base, status_wialon, ctime)
                print(f'Терминал: {terminal} добавлен в БД - Логи ошибок!\n')
            else:
                insert_message(terminal, status_base, status_wialon)
                print(f'Терминал: {terminal} уже есть в БД - Обновляем данные в БД!\n')


def delete_file(terminal):
    os.remove(f'D:\Sources\{terminal}.wln')


def read_file(name, delete_s):
    with open(name, 'r', newline='') as data_file:
        data_reader = csv.reader(data_file, delimiter=';', quotechar='|')
        count_rows = 0
        for row in data_reader:
            if len(row[2]) != 9:
                continue
            search_messages(row)
            count_rows += 1
            write_file()
            terminals_id.clear()
        print('\n')
        data_file.close()
        if delete_s:
            delete_source(name)


def split_packet(packet, number):
    exceptions = ['801', '802', '803', '804', '809']
    while len(packet) != 0:
        length = number_conversion(packet[:2]) * 2
        message = packet[5:length + 4]
        if message[:3] in exceptions:
            terminals_id[number].append(message)
        packet = packet[length + 4:]


def search_messages(row):
    number = row[2]
    packet = row[3][20:]
    if number not in terminals_id.keys():
        terminals_id[number] = []
    split_packet(packet, number)
    return True


def write_file():
    for terminal in terminals_id.keys():
        with io.open(f'D:\Sources\{terminal}.wln', 'a') as my_file2:
            for message in terminals_id[terminal]:
                message_to_write = search_parameters(message)
                log_test = []
                if int(terminal) == 326000864:
                    message_time = datetime.datetime.fromtimestamp(int(message_to_write.split(';')[1]))
                    # print(message_time)
                    log_test.append(f'{message_time} - {message_to_write}\n')
                with open('D:\Port files\log_test.txt', 'a') as log_test_file:
                    log_test_file.write(''.join(log_test))
                my_file2.write(f'{message_to_write}\n')


def delete_source(name):
    os.remove(f'{name}')
    print(f'Файл {name} удален!!!')


while True:
    start_convert()
