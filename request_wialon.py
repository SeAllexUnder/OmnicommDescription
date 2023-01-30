import requests

from for_server import api_key, api_key_status


def login_logout(terminal):

    try:

        """
        Подключение по апи, импорт сообщений, логаут
        """
        terminals = terminal
        extension_read = 'wln'
        token = api_key()
        login = 'https://hst-api.wialon.com/wialon/ajax.html?' \
                'svc=token/login&params=' \
                '{"token":"'f'{token}''"}'  # логин

        response_login = requests.post(login).json()
        eid = response_login['eid']  # получение eid

        # if eid != 0:
        #     print('Успешный логин!\nEID:', eid)
        # else:
        #     print('Ошибка логина!')

        try:
            search_id_terminals = requests.post(
                'https://hst-api.wialon.com/wialon/ajax.html?'
                'svc=core/search_items&params='  # ищём уникальный id терминала
                    '{"spec":'
                    '{"itemsType":"avl_unit",'
                    '"propName":"sys_unique_id",'
                    '"propValueMask":"'f'{terminals}''",'
                    '"sortType":"sys_id",'
                    '"propType":"property",'
                    '"or_logic":"0"},'
                    '"force":"1",'
                    '"flags":"4611686018427387903",'
                    '"from":"0",'
                    '"to":0}&sid='f'{eid}')

            search_id_terminals = search_id_terminals.json()  # получение id терминала
            id = search_id_terminals['items'][0]['id']
            # if id == '':
            #     print('ID терминала не считался:', id)
            # else:
            #     print('ID терминала:', terminal)


            print(f'\nПытаемся загрузить данные на сервер...')

            # file = open(f'{terminals}.{extension_read}', 'rb')
            file = {f'{terminals}.{extension_read}': open(f'D:\Sources\{terminals}.{extension_read}', 'rb')}

            import_message = requests.post('https://hst-api.wialon.com/wialon/ajax.html?'
                                           'svc=exchange/import_messages&params='
                                           '{"itemId":"'f'{id}''",'
                                           '"eventHash": "Answer"}'
                                           '&sid='f'{eid}', files=file)

            if import_message.status_code == requests.codes.ok:
                print(f'Сообщения терминала {terminals} загружены!')

                api_key_status(True)
                return True

            else:
                print('Ошибка импорта сообщений!', import_message.json())

            clear_message_loader = requests.post('https://hst-api.wialon.com/wialon/ajax.html?'
                                                 'svc=messages/unload&params='
                                                 '{}&sid='f'{eid}') # очистка загрузчика
            # print('Очистка загрузчика!',clear_message_loader)
            logout = 'https://hst-api.wialon.com/wialon/ajax.html?svc=core/logout&' \
                     'params=' \
                     '{}&sid='f'{eid}' #выход
            response_logout = requests.post(logout).text
            # if '{"error":0}' in response_logout:
            #     print('Успешный логаут.')
            # else:
            #     print('Ошибка логоута!')
            #file.close()

        except IndexError:
            print('\nТерминал не добавлен на мониторинг!')
            return False

    except KeyError:
        print('Проверьте корректность Wialon токена!')
        api_key_status(False)
