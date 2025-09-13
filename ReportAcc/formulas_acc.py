import numpy as np
from ReportAcc import operations_acc, query_acc


# функция, создающая лист айди реквестов из запроса к бд
def id_query(query):
    cursor.execute(query)
    list_raw = cursor.fetchall()
    id_list = np.empty(0, int)
    for i in range(len(list_raw)):
        id_list = np.append(id_list, int(list_raw[i][0]))
    if len(id_list) == 0:
        return []
    return np.array(id_list)


# следующие 4 функции делают запрос и возвращают словарь из 'req', 'sum', 'ids_list'
def qur_and_save(oper, chat, date):
    query = query_acc.query_account(oper, chat, date)
    cursor.execute(query)
    res = cursor.fetchall()
    req = res[0][0]
    summa = res[0][1]
    if res[0][1] is None:
        summa = 0
    dict_res = {'req': req, 'sum': summa,
                'ids_list': id_query(query_acc.id_query_account(oper, chat, date))}
    return dict_res


def qur_and_save_orchestator(oper, chat, date):
    query = query_acc.query_account_orchestator(oper, chat, date)
    cursor.execute(query)
    res = cursor.fetchall()[0][0]
    dict_res = {'req': res, 'sum': res,
                'ids_list': id_query(query_acc.id_query_account_orchestator(oper, chat, date))}
    return dict_res


def qur_and_save_operator(oper, chat, date):
    query = query_acc.query_account_operator(oper, chat, date)
    cursor.execute(query)
    res = cursor.fetchall()
    req = res[0][0]
    summa = res[0][1]
    if res[0][1] is None:
        summa = 0
    dict_res = {'req': req, 'sum': summa,
                'ids_list': id_query(query_acc.id_query_account_operator(oper, chat, date))}
    return dict_res


def qur_and_save_requester(oper, chat, date):
    query = query_acc.query_account_requester(oper, chat, date)
    cursor.execute(query)
    res = cursor.fetchall()
    req = res[0][0]
    summa = res[0][1]
    if res[0][1] is None:
        summa = 0
    dict_res = {'req': req, 'sum': summa,
                'ids_list': id_query(query_acc.id_query_account_requester(oper, chat, date))}
    return dict_res


def qur_and_save_done0(case, oper, chat, date):
    switch = {0: query_acc.query_account_done0(oper, chat, date),
              1: query_acc.query_account_operator_done0(oper, chat, date),
              2: query_acc.query_account_requester_done0(oper, chat, date)}
    switch_id = {0: query_acc.id_query_account_done0(oper, chat, date),
                 1: query_acc.id_query_account_operator_done0(oper, chat, date),
                 2: query_acc.id_query_account_requester_done0(oper, chat, date)}
    query = switch[case]
    query_id = switch_id[case]
    cursor.execute(query)
    res = cursor.fetchall()[0][0]
    dict_res = {'req': res, 'sum': res, 'ids_list': id_query(query_id)}
    return dict_res


# функция складывает значения по ключам 'req', 'sum' и объединяет по 'ids_list'
def sum_in_dict(*args):
    a = {}
    lists = []
    for index in range(0, len(args)):
        a[index] = args[index]
        lists.extend(a[index]['ids_list'])
    result = {'sum': 0, 'req': 0}
    for k in {'sum', 'req'}:
        for ii in range(0, len(a)):
            item = a[ii].get(k, 0)
            result[k] += item
    result['ids_list'] = lists
    # print('result=', result)
    return result


# функция вычитает значения по ключам 'req', 'sum' и удаляет по 'ids_list'
# сейчас удаление по 'ids_list' только для 2 параметров
def del_in_dict(*args):
    a = {}
    for index in range(0, len(args)):
        a[index] = args[index]
    result = {k: abs(a[ii].get(k, 0) - a[ii + 1].get(k, 0)) for k in {'sum', 'req'} for ii in range(0, len(a) - 1)}
    result['ids_list'] = list(set(args[0]['ids_list']) - set(args[1]['ids_list']))
    # print('result=', result)
    return result


def zapolni_dict_acc(conn, date):
    global cursor
    cursor = conn.cursor()

    # получаю операции из файла operations_acc
    oper_1 = operations_acc.oper1
    oper_2 = operations_acc.oper2
    oper_3 = operations_acc.oper3
    oper_4 = operations_acc.oper4
    chat = operations_acc.chatnames
    oper_n_a = operations_acc.oper_without_sla
    oper_all = np.append(oper_1, np.append(oper_2, np.append(oper_3, oper_4)))
    null_dict = {'req': 0, 'sum': 0, 'ids_list': []}

    # задаю словари для всех частей таблицы
    dict_total_tc = dict.fromkeys(oper_all)
    dict_total_tc_done0 = dict.fromkeys(oper_all)

    dict_total_bq = dict.fromkeys(oper_all)
    dict_total_bq_done0 = dict.fromkeys(oper_all)

    dict_bq_ext = dict.fromkeys(oper_all)
    dict_bq_ext_done0 = dict.fromkeys(oper_all)

    dict_bq_tc = dict.fromkeys(oper_all)
    dict_bq_tc_done0 = dict.fromkeys(oper_all)

    for i in ["'R1'", "'R2'", "'R6'", "'R8'", "'R9'", "'R21'",
              "'G2'", "'G3'", "'G4'", "'G6'", "'G7'", "'G11'", "'G12'", "'G17'",
              "'Y2'", "'Y4'", "'Y5'", "'Y8'", "'Y10'", "'Y15'", "'Y17'", "'Y18'", "'Y19'", "'Y20'", "'Y21'", "'Y22'",
              "'Y28'", "'Y29'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[0], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[0], date)
        # total bq
        dict_total_bq[i] = qur_and_save(i, chat[1], date)
        dict_total_bq_done0[i] = qur_and_save_done0(0, i, chat[1], date)
        # bq ext
        dict_bq_ext[i] = qur_and_save_requester(i, chat[1], date)
        dict_bq_ext_done0[i] = qur_and_save_done0(2, i, chat[1], date)
        # bq tc
        dict_bq_tc[i] = del_in_dict(dict_total_bq[i], dict_bq_ext[i])
        dict_bq_tc_done0[i] = del_in_dict(dict_total_bq_done0[i], dict_bq_ext_done0[i])

    for i in ["'G1'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[0], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[0], date)
        # total bq
        dict_total_bq[i] = sum_in_dict(qur_and_save(i, chat[1], date),
                                       qur_and_save(i, chat[15], date)
                                       )
        dict_total_bq_done0[i] = sum_in_dict(qur_and_save_done0(0, i, chat[1], date),
                                             qur_and_save_done0(0, i, chat[15], date)
                                             )
        # bq ext
        dict_bq_ext[i] = qur_and_save_requester(i, chat[1], date)
        dict_bq_ext_done0[i] = qur_and_save_done0(2, i, chat[1], date)
        # bq tc
        dict_bq_tc[i] = del_in_dict(dict_total_bq[i], dict_bq_ext[i])
        dict_bq_tc_done0[i] = del_in_dict(dict_total_bq_done0[i], dict_bq_ext_done0[i])

    for i in ["'R10'", "'Y25'", "'Y16'", "'G13'", "'G18'"]:
        # total tc
        dict_total_tc[i] = null_dict
        dict_total_tc_done0[i] = null_dict
        # total bq
        dict_total_bq[i] = qur_and_save(i, chat[1], date)
        dict_total_bq_done0[i] = qur_and_save_done0(0, i, chat[1], date)
        # bq ext
        dict_bq_ext[i] = dict_total_bq[i]
        dict_bq_ext_done0[i] = dict_total_bq_done0[i]
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'Y23'"]:
        # total tc
        dict_total_tc[i] = null_dict
        dict_total_tc_done0[i] = null_dict
        # total bq
        dict_total_bq[i] = qur_and_save(i, chat[3], date)
        dict_total_bq_done0[i] = qur_and_save_done0(0, i, chat[3], date)
        # bq ext
        dict_bq_ext[i] = dict_total_bq[i]
        dict_bq_ext_done0[i] = dict_total_bq_done0[i]
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'Y1'", "'Y-RF1'", "'Y-RF4'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[0], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[0], date)
        # total bq
        dict_total_bq[i] = qur_and_save(i, chat[1], date)
        dict_total_bq_done0[i] = qur_and_save_done0(0, i, chat[1], date)
        # bq ext
        dict_bq_ext[i] = sum_in_dict(qur_and_save_requester(i, chat[1], date),
                                     qur_and_save(i, chat[4], date),
                                     qur_and_save(i, chat[7], date)
                                     )
        dict_bq_ext_done0[i] = sum_in_dict(qur_and_save_done0(2, i, chat[1], date),
                                           qur_and_save_done0(0, i, chat[4], date),
                                           qur_and_save_done0(0, i, chat[7], date)
                                           )
        # bq tc
        dict_bq_tc[i] = del_in_dict(dict_total_bq[i], dict_bq_ext[i])
        dict_bq_tc_done0[i] = del_in_dict(dict_total_bq_done0[i], dict_bq_ext_done0[i])

    for i in ["'Special'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[5], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[5], date)
        # total bq
        dict_total_bq[i] = null_dict
        dict_total_bq_done0[i] = null_dict
        # bq ext
        dict_bq_ext[i] = null_dict
        dict_bq_ext_done0[i] = null_dict
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'Exclusive'"]:
        # total tc
        dict_total_tc[i] = qur_and_save("'Y11'", chat[2], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, "'Y11'", chat[2], date)
        # total bq
        dict_total_bq[i] = sum_in_dict(qur_and_save("'Y11'", chat[9], date),
                                       qur_and_save("'Y24'", chat[9], date))
        dict_total_bq_done0[i] = sum_in_dict(qur_and_save_done0(0, "'Y11'", chat[9], date),
                                             qur_and_save_done0(0, "'Y24'", chat[9], date))
        # bq ext
        dict_bq_ext[i] = dict_total_bq[i]
        dict_bq_ext_done0[i] = dict_total_bq_done0[i]
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'Account acceptance procedure'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[6], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[6], date)
        # total bq
        dict_total_bq[i] = qur_and_save(i, chat[11], date)
        dict_total_bq_done0[i] = qur_and_save_done0(0, i, chat[11], date)
        # bq ext
        dict_bq_ext[i] = dict_total_bq[i]
        dict_bq_ext_done0[i] = dict_total_bq_done0[i]
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'Onchain confirmation'", "'Convert-to-USDT20 confirmation'"]:
        # total tc
        dict_total_tc[i] = sum_in_dict(qur_and_save_orchestator(i, chat[7], date),
                                       qur_and_save_orchestator(i, chat[16], date))
        dict_total_tc_done0[i] = null_dict
        # total bq
        dict_total_bq[i] = qur_and_save_orchestator(i, chat[4], date)
        dict_total_bq_done0[i] = null_dict
        # bq ext
        dict_bq_ext[i] = dict_total_bq[i]
        dict_bq_ext_done0[i] = dict_total_bq_done0[i]
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'Offchain confirmation'"]:
        # total tc
        dict_total_tc[i] = qur_and_save_orchestator(i, chat[16], date)
        dict_total_tc_done0[i] = null_dict
        # total bq
        dict_total_bq[i] = sum_in_dict(qur_and_save_orchestator(i, chat[4], date),
                                       qur_and_save_orchestator(i, chat[7], date))
        dict_total_bq_done0[i] = null_dict
        # bq ext
        dict_bq_ext[i] = dict_total_bq[i]
        dict_bq_ext_done0[i] = dict_total_bq_done0[i]
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'G9'", "'Y27'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[0], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[0], date)
        # total bq
        dict_total_bq[i] = null_dict
        dict_total_bq_done0[i] = null_dict
        # bq ext
        dict_bq_ext[i] = null_dict
        dict_bq_ext_done0[i] = null_dict
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'G10'", "'G19'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[0], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[0], date)
        # total bq
        dict_total_bq[i] = sum_in_dict(qur_and_save(i, chat[1], date),
                                       qur_and_save(i, chat[4], date),
                                       qur_and_save(i, chat[7], date))
        dict_total_bq_done0[i] = sum_in_dict(qur_and_save_done0(0, i, chat[1], date),
                                             qur_and_save_done0(0, i, chat[4], date),
                                             qur_and_save_done0(0, i, chat[7], date))
        # bq ext
        dict_bq_ext[i] = sum_in_dict(qur_and_save_requester(i, chat[1], date),
                                     qur_and_save(i, chat[4], date),
                                     qur_and_save(i, chat[7], date))
        dict_bq_ext_done0[i] = sum_in_dict(qur_and_save_done0(2, i, chat[1], date),
                                           qur_and_save_done0(0, i, chat[4], date),
                                           qur_and_save_done0(0, i, chat[7], date))
        # bq tc
        dict_bq_tc[i] = qur_and_save_operator(i, chat[1], date)
        dict_bq_tc_done0[i] = qur_and_save_done0(1, i, chat[1], date)

    for i in ["'Fees volumes report'"]:
        # total tc
        dict_total_tc[i] = null_dict
        dict_total_tc_done0[i] = null_dict
        # total bq
        dict_total_bq[i] = qur_and_save(i, chat[13], date)
        dict_total_bq_done0[i] = qur_and_save_done0(0, i, chat[13], date)
        # bq ext
        dict_bq_ext[i] = dict_total_bq[i]
        dict_bq_ext_done0[i] = dict_total_bq_done0[i]
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'Y13'"]:
        # total tc
        dict_total_tc[i] = sum_in_dict(qur_and_save(i, chat[8], date),
                                       qur_and_save(i, chat[2], date),
                                       qur_and_save(i, chat[16], date))
        dict_total_tc_done0[i] = sum_in_dict(qur_and_save_done0(0, i, chat[8], date),
                                             qur_and_save_done0(0, i, chat[2], date),
                                             qur_and_save_done0(0, i, chat[16], date))
        # total bq
        dict_total_bq[i] = sum_in_dict(qur_and_save(i, chat[12], date),
                                       qur_and_save(i, chat[4], date),
                                       qur_and_save(i, chat[9], date))
        dict_total_bq_done0[i] = sum_in_dict(qur_and_save_done0(0, i, chat[12], date),
                                             qur_and_save_done0(0, i, chat[4], date),
                                             qur_and_save_done0(0, i, chat[9], date))
        # bq ext
        dict_bq_ext[i] = sum_in_dict(qur_and_save(i, chat[4], date),
                                     qur_and_save(i, chat[12], date),
                                     qur_and_save(i, chat[9], date))
        dict_bq_ext_done0[i] = sum_in_dict(qur_and_save_done0(0, i, chat[4], date),
                                           qur_and_save_done0(0, i, chat[12], date),
                                           qur_and_save_done0(0, i, chat[9], date))
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'Send a letter'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[10], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[10], date)
        # total bq
        dict_total_bq[i] = null_dict
        dict_total_bq_done0[i] = null_dict
        # bq ext
        dict_bq_ext[i] = null_dict
        dict_bq_ext_done0[i] = null_dict
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    for i in ["'G5'"]:
        # total tc
        dict_total_tc[i] = sum_in_dict(qur_and_save(i, chat[0], date),
                                       qur_and_save(i, chat[16], date))
        dict_total_tc_done0[i] = sum_in_dict(qur_and_save_done0(0, i, chat[0], date),
                                             qur_and_save_done0(0, i, chat[16], date))
        # total bq
        dict_total_bq[i] = sum_in_dict(qur_and_save(i, chat[1], date),
                                       qur_and_save(i, chat[4], date),
                                       qur_and_save(i, chat[7], date))
        dict_total_bq_done0[i] = sum_in_dict(qur_and_save_done0(0, i, chat[1], date),
                                             qur_and_save_done0(0, i, chat[4], date),
                                             qur_and_save_done0(0, i, chat[7], date))
        # bq ext
        dict_bq_ext[i] = sum_in_dict(qur_and_save_requester(i, chat[1], date),
                                     qur_and_save(i, chat[4], date),
                                     qur_and_save(i, chat[7], date))
        dict_bq_ext_done0[i] = sum_in_dict(qur_and_save_done0(2, i, chat[1], date),
                                           qur_and_save_done0(0, i, chat[4], date),
                                           qur_and_save_done0(0, i, chat[7], date))
        # bq tc
        dict_bq_tc[i] = qur_and_save_operator(i, chat[1], date)
        dict_bq_tc_done0[i] = qur_and_save_done0(1, i, chat[1], date)

    for i in ["'Y26'"]:
        # total tc
        dict_total_tc[i] = qur_and_save(i, chat[14], date)
        dict_total_tc_done0[i] = qur_and_save_done0(0, i, chat[14], date)
        # total bq
        dict_total_bq[i] = null_dict
        dict_total_bq_done0[i] = null_dict
        # bq ext
        dict_bq_ext[i] = null_dict
        dict_bq_ext_done0[i] = null_dict
        # bq tc
        dict_bq_tc[i] = null_dict
        dict_bq_tc_done0[i] = null_dict

    dict_total = dict.fromkeys(oper_all)
    dict_total_done0 = dict.fromkeys(oper_all)

    for item in oper_all:
        dict_total[item] = sum_in_dict(dict_total_tc[item], dict_total_bq[item])
        dict_total_done0[item] = sum_in_dict(dict_total_tc_done0[item], dict_total_bq_done0[item])

    print(dict_total)

    print("Total req=", sum(dict_total[item]['req'] for item in oper_all))
    print("Total op sum=", sum(dict_total[item]['sum'] for item in oper_all))
    print('')
    return dict_total_tc, dict_total_bq, dict_bq_ext, dict_bq_tc, dict_total, \
        dict_total_tc_done0, dict_total_bq_done0, dict_bq_ext_done0, dict_bq_tc_done0, dict_total_done0
