import numpy as np
from ReportMain import sla_common
from ReportTransf import operations_tr


def time_id_tr(id_all):
    dict_sla = {}
    for ids in id_all:
        item = int(ids)
        sum_done = sla_common.num_oper_id(item, cursor)
        time_all = sla_common.dt_query(item, cursor)
        if time_all is None:
            time_sla = 0
        else:
            time_sla = (int(float(time_all)) - sla_common.dur_query(item, cursor)) / sum_done
        dict_sla[item] = {
            'sla': time_sla,
            'sum_done': sum_done
        }
        print(item, '', dict_sla[item]['sla'], '', dict_sla[item]['sum_done'])
    return dict_sla


def calculation_sla(index_list, sla_value, false_sla_value, deleted_sla, list_deleted_sla,
                    list_false_sla, dict_sla):
    for item in index_list:
        if dict_sla[item]['sla'] < 0 or dict_sla[item]['sla'] > 3600:
            # dict_sla[item]['sla'] = sla_value
            deleted_sla += 1
            list_deleted_sla = np.append(list_deleted_sla, item)
        elif dict_sla[item]['sla'] > sla_value:
            sum_done = dict_sla[item]['sum_done']
            false_sla_value += sum_done
            list_false_sla[item] = {'sum_done': sum_done,
                                    'reason': '',
                                    'type': ''}
    return false_sla_value, deleted_sla, list_deleted_sla, list_false_sla


def srednee_sla(index_list, tr_value, dur_value):
    tr_value = round(tr_value / (len(index_list) + 1))
    dur_value = round(dur_value / (len(index_list) + 1))
    return tr_value, dur_value


def number_additonal_req(list_false_sla):
    count = 0
    list_add_req = np.empty(0, int)
    for oper in list(list_false_sla.keys()):
        add_oper = ''' SELECT reason FROM public."HistoryReason"
        WHERE request_id = {} AND reason = 'Additional requests' AND deleted = false  '''.format(oper)
        cursor.execute(add_oper)
        number = cursor.fetchall()
        if not number:
            list_false_sla[oper]['reason'] = 'ops'
        else:
            list_false_sla[oper]['reason'] = 'add_req'
            count += list_false_sla[oper]['sum_done']
    return count, list_add_req


def number_rf_error():
    count = 0
    return count


def number_orch_lag(list_false_sla):
    count = 0
    for oper in list_false_sla:
        add_oper = ''' SELECT reason FROM public."HistoryReason"
      WHERE request_id = {} AND reason = 'Orchestrator lag' AND deleted = false '''.format(oper)
        cursor.execute(add_oper)
        number = cursor.fetchall()
        if number:
            list_false_sla[oper]['reason'] = 'orch_lag'
            count += list_false_sla[oper]['sum_done']
        else:
            list_false_sla[oper]['reason'] = 'ops'
        # count += number
    return count


def operator_fsla(list_false_sla, dict_all_sla, check_sla, sla_dict):
    list_all = list(dict_all_sla.keys())
    list_false = list(list_false_sla.keys())
    data_sla_detail = sla_common.col_names_for_sla_oper
    for item in list_all:
        # a = [410154, 410155, 410159, 410161]
        # str_a = '{}'.format(a).replace('[', '(').replace(']', ')')
        if item not in check_sla:
            ops_taken = sla_dict[item]['op_taken']
            ops_done = sla_dict[item]['op_done']
        else:
            ops_taken = sla_common.query_operator_fsla(item, "'Taken'", cursor)
            ops_done = sla_common.query_operator_fsla(item, "'Done'", cursor)
        link = sla_common.link_for_sla(item, cursor)
        operation, date = sla_common.operation_date_for_sla(item, cursor)
        sum_oper_done = sla_common.num_oper_id(item, cursor)
        if item in list_false:
            is_exceed = 'y'
            sla_minute = 60 if list_false_sla[item]['type'] == 'am' else 0
            reason = list_false_sla[item]['reason']
        else:
            is_exceed = 'n'
            sla_minute = 0
            reason = ''
        data_sla_detail += [[item, 'transfers', 'tc',
                             date, operation, sum_oper_done, link + ' ', ops_taken, ops_done,
                             reason, dict_all_sla[item]['sla'],
                             str(operations_tr.dict_transf_sla["'" + operation + "'"] + sla_minute),
                             is_exceed
                             ]]
    return data_sla_detail


def final_result(conn, dict_am_manual, dict_am_cancel, dict_am_error,
                 dict_m_suc, dict_m_cancel, dict_m_error):
    global cursor
    cursor = conn.cursor()

    op_am = operations_tr.oper_auto_manual
    op_cm = operations_tr.oper_custom_mmops
    dict_sla = operations_tr.dict_transf_sla
    op_all = np.append(op_am, op_cm)

    dict_id_am = dict.fromkeys(op_am)
    dict_id_m = dict.fromkeys(op_all)

    id_all_am = []
    id_all_m = []

    for oper in op_am:
        dict_id_am[oper] = np.append(dict_am_manual[oper], np.append(dict_am_cancel[oper], dict_am_error[oper]))
        id_all_am.extend(dict_id_am[oper])
    for oper in op_all:
        dict_id_m[oper] = np.append(dict_m_suc[oper], np.append(dict_m_cancel[oper], dict_m_error[oper]))
        id_all_m.extend(dict_id_m[oper])
    id_all = sorted(np.append(id_all_am, id_all_m))

    # Создание таблицы id + кол-во opera + time
    ids = id_all
    list_len = max(ids) + 1
    print('Lenght of sla list = {}'.format(len(id_all)))
    print('Max index = {}'.format(int(list_len)))
    # dict_all_sla = time_id_tr(id_all)
    # Запрос из БД на рассчитанное СЛА
    db_sla_lists, db_sla_data, db_sla_dict, db_sla_dict_ops = sla_common.sla_data_from_db(id_all, cursor)
    # проверка на совпадения
    check_sla_from_db = list(set(id_all) - set(list(db_sla_data['request_id'])))
    if not check_sla_from_db:
        print('Все значения SLA уже были рассчитаны в БД')
        dict_all_sla = db_sla_dict.copy()
    else:
        print('Всего реквестов {}, в БД было рассчитано {}'.format(len(id_all), len(db_sla_lists)))
        print('Запускаю расчет по {} реквестам'.format(len(check_sla_from_db)))
        print(check_sla_from_db)
        dict_eval_sla = time_id_tr(check_sla_from_db)
        dict_all_sla = dict_eval_sla | db_sla_dict

    dict_am_sla = dict(zip(op_am, [0] * len(op_am)))
    dict_m_sla = dict(zip(op_all, [0] * len(op_all)))

    deleted_sla = 0
    list_deleted_sla = np.empty(0, int)
    list_false_sla = {}

    for oper in op_am:
        dict_am_sla[oper], deleted_sla, list_deleted_sla, list_false_sla = calculation_sla(dict_id_am[oper],
                                                                                           dict_sla[oper] + 60,
                                                                                           dict_am_sla[oper],
                                                                                           deleted_sla,
                                                                                           list_deleted_sla,
                                                                                           list_false_sla,
                                                                                           dict_all_sla)

    for oper in op_all:
        dict_m_sla[oper], deleted_sla, list_deleted_sla, list_false_sla = calculation_sla(dict_id_m[oper],
                                                                                          dict_sla[oper],
                                                                                          dict_m_sla[oper],
                                                                                          deleted_sla,
                                                                                          list_deleted_sla,
                                                                                          list_false_sla,
                                                                                          dict_all_sla)

    for item in list_false_sla:
        if item in id_all_am:
            list_false_sla[item]['type'] = 'am'
        elif item in id_all_m:
            if item in dict_id_m["'custom'"]:
                list_false_sla[item]['type'] = 'cus'
            elif item in dict_id_m["'mmops'"]:
                list_false_sla[item]['type'] = 'mmo'
            else:
                list_false_sla[item]['type'] = 'm'
        else:
            print('Error')

    add_req, list_add_req = number_additonal_req(list_false_sla)
    rf_error = number_rf_error()
    orch_lag = number_orch_lag(list_false_sla)
    list_sla_reason = [add_req, rf_error, orch_lag]
    data_sla_detail = operator_fsla(list_false_sla, dict_all_sla, check_sla_from_db, db_sla_dict_ops)
    return dict_am_sla, dict_m_sla, deleted_sla, list_sla_reason, list_deleted_sla, list_false_sla, data_sla_detail
