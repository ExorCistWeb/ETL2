import numpy as np
from ReportTransf import operations_tr, query_tr

oper_am = operations_tr.oper_auto_manual
oper_cusmmo = operations_tr.oper_custom_mmops
oper_all = np.append(oper_am, oper_cusmmo)
oper_sla = operations_tr.oper_sla_names


def id_list_from_qur(cursor, oper, date, query):
    cursor.execute(query(oper, date))
    list = cursor.fetchall()
    id_list = np.empty(0, int)
    for i in range(len(list)):
        id_list = np.append(id_list, int(list[i][0]))
    return id_list


def qur_and_save(cursor, oper, date, query):
    cursor.execute(query(oper, date))
    res = cursor.fetchall()[0][0]
    return res


def last_reason_sum(cursor, id_list):
    can_err = [0] * 2
    id_can = np.empty(0, int)
    id_err = np.empty(0, int)
    for oper in id_list:
        cursor.execute(query_tr.last_reason(oper))
        reason_1 = cursor.fetchall()
        if reason_1 != []:
            reason = reason_1[0][0]
            if (reason == 'Additional requests'):
                cursor.execute(query_tr.pre_last_reason(oper))
                reason_2 = cursor.fetchall()
                if reason_2 != []:
                    reason = reason_2[0][0]
                else:
                    reason = ''
        else:
            reason = ''
        # cancel
        if (reason in ['Transfers disabled', 'Transfers forbidden', 'Duplicate', 'Fee error',
                       'Canceled by customer', 'Done by customer']):
            can_err[0] += 1  # это в Cancel
            id_can = np.append(id_can, oper)
        # errors
        elif reason in ['Insufficient funds', 'Failed', 'No wl', 'Other reason']:
            can_err[1] += 1  # это в Errors
            id_err = np.append(id_err, oper)
    return can_err, id_can, id_err


def result_can_err(cursor, oper, date, query_not_done, chat_filter, _type):
    cursor.execute(query_not_done(oper, date, chat_filter))
    list_req = cursor.fetchall()
    id_list = np.empty(0, int)
    for i in range(len(list_req)):
        id_list = np.append(id_list, int(list_req[i][0]))
    can_err, id_can, id_err = last_reason_sum(cursor, id_list)
    if _type == 'Cancel':
        return can_err[0], list(id_can)
    elif _type == 'Error':
        return can_err[1], list(id_err)
    else:
        return 0


def zapolni_list_id_tr(conn, date):
    cursor = conn.cursor()

    # Словари, которые заполняются запросами
    dict_am_auto = dict.fromkeys(oper_am)
    dict_am_cancel = dict.fromkeys(oper_am)
    dict_am_error = dict.fromkeys(oper_am)
    dict_am_manual = dict.fromkeys(oper_am)

    dict_m_suc = dict.fromkeys(oper_all)
    dict_m_bot = dict.fromkeys(oper_all)
    dict_m_cancel = dict.fromkeys(oper_all)
    dict_m_error = dict.fromkeys(oper_all)

    for oper in oper_am:
        dict_am_auto[oper] = id_list_from_qur(cursor, oper, date, query_tr.id_query_am_auto)
        dict_am_manual[oper] = id_list_from_qur(cursor, oper, date, query_tr.id_query_am_am)
        dict_am_cancel[oper] = result_can_err(cursor, oper, date,
                                              query_tr.id_query_am_cancel, 'all','Cancel')[1]
        dict_am_error[oper] = result_can_err(cursor, oper, date,
                                             query_tr.id_query_am_error, 'all','Error')[1]

    for oper in oper_all:
        if (oper != "'mmops'" and oper != "'custom'"):
            dict_m_suc[oper] = id_list_from_qur(cursor, oper, date, query_tr.id_query_m_suc)
            dict_m_cancel[oper] = result_can_err(cursor, oper, date,
                                                 query_tr.id_query_m_cancel, 'all', 'Cancel')[1]
            dict_m_error[oper] = result_can_err(cursor, oper, date,
                                                query_tr.id_query_m_error, 'all', 'Error')[1]
        else:
            dict_m_suc[oper] = id_list_from_qur(cursor, oper, date, query_tr.id_query_cusmmo_suc)
            if oper == "'mmops'":
                dict_m_bot[oper] = id_list_from_qur(cursor, oper, date, query_tr.id_query_mmops_bot)
            # нужно ли считать Not Done от бота?
            dict_m_cancel[oper] = result_can_err(cursor, oper, date,
                                                 query_tr.id_query_cusmmo_not_done,'all','Cancel')[1]
            dict_m_error[oper] = result_can_err(cursor, oper, date,
                                                query_tr.id_query_cusmmo_not_done, 'all','Error')[1]
    return dict_am_auto, dict_am_manual, dict_am_cancel, dict_am_error,\
           dict_m_suc, dict_m_bot, dict_m_cancel, dict_m_error
