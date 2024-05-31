from parameters_math import number_conversion, parameter_math, get_parameters_mask
import glob


def search_parameters(message):
    all_pgn = get_parameters_mask()
    new_line = []
    for i in range(len(all_pgn)):
        pgn_line = []
        keys = list(all_pgn.keys())
        if keys[i] in message:
            res_line = message[message.index(keys[i]) + 2:]
        else:
            continue
        for k in range(i + 1, len(all_pgn)):
            next_pgn = keys[k]
            if next_pgn in res_line:
                pgn_line = res_line[:res_line.index(next_pgn)]
                break
            if k == len(all_pgn) - 1:
                pgn_line = res_line
        if i == len(all_pgn) - 1:
            pgn_line = res_line
        try:
            new_line = (search_SPN(all_pgn.get(keys[i]), pgn_line, new_line))
        except ValueError:
            pass
    return convert_to_write(new_line)


def search_SPN(pgn, pgn_line, new_line):
    """
    new_line.append(name)
    new_line.append(parameter_math(number_conversion(value_hex), coef, operand))
    return: new_line
    """
    stop_keys = [i[0][1] for i in pgn]
    for spn in pgn:
        key = spn[0]
        start_hex = key[0]
        stop_hex = key[1]
        len_key = len(start_hex)
        coef = spn[1]
        operand = spn[2]
        max_lenght = spn[3]
        name = spn[4]
        if name == 'spn190' and stop_hex not in pgn_line:
            stop_hex = 'd00f'
        if stop_hex not in pgn_line:
            for i in range(len(stop_keys)):
                if stop_keys[i] == start_hex or stop_keys[i] not in pgn_line:
                    continue
                else:
                    stop_hex = stop_keys[i]
                    break
        # print(start_hex)
        # print(stop_hex)
        # if name == 'spn245':
        #     print(pgn_line)
        #     print(start_hex)
        #     print(stop_hex)
        if start_hex not in pgn_line or stop_hex not in pgn_line:
            # new_line.append(name)
            # new_line.append(0)
            continue
        start = pgn_line.index(start_hex)
        stop = pgn_line.index(stop_hex)
        if start >= stop:
            pgn_line = pgn_line[stop + 2:]
            start = pgn_line.index(start_hex)
            stop = pgn_line.index(stop_hex)
        if stop - start == 2:
            stop += 2
        if stop - start < max_lenght + len_key:
            shift = 1
            for shift_stop in pgn_line:
                shift_stop = pgn_line[stop + shift:stop + shift + 2]
                if stop_hex == shift_stop and stop - start + shift == max_lenght + 2:
                    stop = stop + shift
                    break
                shift += 1
            # if spn[0][2:] == pgn_line[stop+2:stop+4]:
            #     print('сдвиг')
            #     stop += 2
        if stop - start > max_lenght + len_key:
            pass
        else:
            value_hex = pgn_line[start + len_key: stop]
            value = parameter_math(number_conversion(value_hex), coef, operand)
            new_line.append(name)
            new_line.append(value)
            # if name == 'adc1':
            #     print(f'{name}: {value}')
            # new_line.append(f'{value}')
            pgn_line = pgn_line[stop:]
    return new_line


def convert_to_write(new_line):
    line_to_write = []
    parameter_names = [['time', 'Долгота', 'Широта', 'speed', 'direction'],
                       ['ALT', 'mileage', 'pwr_ext', 'adc1', 'adc2', 'adc3', 'adc4', 'adc5', 'adc6'],
                       ['SATS', 'flg', 'timp', 'timeGPS',
                        'spn70', 'spn91', 'spn100', 'spn110', 'spn174', 'spn175', 'spn182', 'spn184', 'spn190',
                        'spn244', 'spn245', 'spn247', 'spn250', 'spn521', 'spn522', 'spn527', 'spn582', 'spn597',
                        'spn598', 'spn914', 'spn916', 'spn928', 'spn1624', 'spn1821', 'spn1856',
                        'temp1', 'clls1', 'stat1', 'temp2', 'clls2', 'stat2', 'temp3',
                        'clls3', 'stat3', 'temp4', 'clls4', 'stat4']
                       ]
    for parameter_group in parameter_names:
        if parameter_names.index(parameter_group) == 0:
            line_to_write.append('REG;')
            separator = ';'
            for parameter in parameter_group:
                if parameter in new_line:
                    if parameter == 'speed' and new_line[new_line.index(parameter) + 1] > 200:
                        line_to_write.append('0;')
                    else:
                        line_to_write.append(f'{new_line[new_line.index(parameter) + 1]}{separator}')
                else:
                    line_to_write.append('0;')
        else:
            while len(parameter_group) != 0:
                parameter = parameter_group.pop(0)
                separator = ','
                if parameter in new_line:
                    line_to_write.append(f'{parameter}:{new_line[new_line.index(parameter) + 1]}{separator}')
                if len(parameter_group) == 0:
                    separator = ';'
                    line_to_write[-1] = line_to_write[-1][:-1] + separator
    line_to_write.append(';;;')
    return ''.join(line_to_write)




