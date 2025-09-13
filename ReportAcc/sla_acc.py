import numpy as np
from ReportMain import sla_common
from ReportAcc import operations_acc


def number_platform_error():
    count = 0
    return count


def number_rf_error():
    count = 0
    return count


def get_key_by_value(dictionary, value):
    res = None
    for key in dictionary.keys():
        if value in dictionary[key]:
            res = key
    return res


def time_id_acc(ids_list, dict_all):
    dict_sla = {}
    for item in ids_list:
        sum_done = sla_common.num_oper_id(item, cursor)
        oper_name = get_key_by_value(dict_all, item)
        if oper_name == "'Fees volumes report'":
            time_all = sla_common.dr_query(item, cursor)
        else:
            time_all = sla_common.dt_query(item, cursor)
        if time_all is None:
            time_sla = 0
            duration = 0
        else:
            duration = (int(float(time_all)) - sla_common.dur_query(item, cursor))
            time_sla = duration / sum_done
        dict_sla[item] = {
            'sla': time_sla,
            'sum_done': sum_done
        }
        print(item, '', dict_sla[item]['sla'], '', dict_sla[item]['sum_done'], "duration =", duration)
    return dict_sla


def proverka_podschet(dict_id, dict_false, list_deleted_sla, dict_false_sla, oper_all, dict_sla, dict_norm_sla):
    for oper in oper_all:
        ids = dict_id[oper]
        for item in ids:
            if (dict_sla[item]['sla'] < 0 or dict_sla[item]['sla'] > 3600)\
                    or (5400 < dict_sla[item]['sla'] < 28800 and dict_sla[item]['sum_done'] > 30):
                # dict_sla[item]['sla'] = dict_norm_sla[oper]
                list_deleted_sla = np.append(list_deleted_sla, item)
            elif dict_sla[item]['sla'] > dict_norm_sla[oper]:
                sum_done = dict_sla[item]['sum_done']
                dict_false[oper] += sum_done
                dict_false_sla[item] = sum_done
    return dict_false, list_deleted_sla, dict_false_sla


def operator_fsla(dict_false_sla, dict_all_sla, dict_id_tc_tot, dict_id_bq_ext, dict_id_bq_tc, check_sla, sla_dict):
    list_all = list(dict_all_sla.keys())
    list_false = list(dict_false_sla.keys())

    data_sla_detail = sla_common.col_names_for_sla_oper
    for item in list_all:
        if item not in check_sla:
            ops_taken = sla_dict[item]['op_taken']
            ops_done = sla_dict[item]['op_done']
        else:
            ops_taken = sla_common.query_operator_fsla(item, "'Taken'", cursor)
            ops_done = sla_common.query_operator_fsla(item, "'Done'", cursor)
        link = sla_common.link_for_sla(item, cursor)
        operation, date = sla_common.operation_date_for_sla(item, cursor)
        if operation in ['Y11', 'Y24']:
            operation = 'Exclusive'
        sum_oper_done = sla_common.num_oper_id(item, cursor)
        is_exceed = 'y' if item in list_false else 'n'
        if item in dict_id_tc_tot["'" + operation + "'"]:
            tc_or_bq = 'tc'
        elif item in dict_id_bq_ext["'" + operation + "'"]:
            tc_or_bq = 'bq_ext'
        elif item in dict_id_bq_tc["'" + operation + "'"]:
            tc_or_bq = 'bq_tc'
        else:
            tc_or_bq = 'indefined'
        data_sla_detail += [[item, 'accounts', tc_or_bq,
                             date, operation, sum_oper_done, link + ' ', ops_taken, ops_done,
                             'ops_exceed',
                             dict_all_sla[item]['sla'], str(operations_acc.dict_acc_sla["'" + operation + "'"]),
                             is_exceed
                             ]]
    return data_sla_detail


def final_result(conn, date, op_all, dict_tc_tot, dict_bq_tot, dict_bq_ext, dict_bq_tc):
    global cursor
    cursor = conn.cursor()
    dict_norm_sla = operations_acc.dict_acc_sla

    dict_id_tc_tot = dict.fromkeys(op_all)
    dict_id_bq_tot = dict.fromkeys(op_all)
    dict_id_bq_ext = dict.fromkeys(op_all)
    dict_id_bq_tc = dict.fromkeys(op_all)
    for oper in op_all:
        dict_id_tc_tot[oper] = dict_tc_tot[oper]['ids_list']
        # dict_id_bq_tot[oper] = dict_bq_tot[oper]['ids_list']
        dict_id_bq_ext[oper] = dict_bq_ext[oper]['ids_list']
        dict_id_bq_tc[oper] = dict_bq_tc[oper]['ids_list']

    list_deleted_sla = np.empty(0, int)
    dict_false_sla = {}

    # все id в один лист и словарь с операциями
    id_all = []
    dict_all = {}
    for oper in op_all:
        list_tc = list(dict_id_tc_tot[oper])
        list_bq_ex = list(dict_id_bq_ext[oper])
        list_bq_tc = list(dict_id_bq_tc[oper])
        list_new = list_tc + list_bq_ex + list_bq_tc
        dict_all[oper] = list_new
        if list_new:
            id_all += list_new

    print('Lenght of sla list = {}'.format(len(id_all)))
    print('Max index = {}'.format(max(id_all)))
    # dict_sla_all = time_id_acc(id_all, dict_all)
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
        dict_eval_sla = time_id_acc(check_sla_from_db, dict_all)
        dict_all_sla = dict_eval_sla | db_sla_dict

    # Создание словарей с кол-вом false sla
    dict_false_tc_tot = dict(zip(op_all, [0] * len(op_all)))
    dict_false_bq_tot = dict(zip(op_all, [0] * len(op_all)))
    dict_false_bq_ext = dict(zip(op_all, [0] * len(op_all)))
    dict_false_bq_tc = dict(zip(op_all, [0] * len(op_all)))

    # Заполнение словарей
    dict_false_tc_tot, list_deleted_sla, dict_false_sla = proverka_podschet(dict_id_tc_tot, dict_false_tc_tot,
                                                                            list_deleted_sla, dict_false_sla, op_all,
                                                                            dict_all_sla, dict_norm_sla)
    dict_false_bq_ext, list_deleted_sla, dict_false_sla = proverka_podschet(dict_id_bq_ext, dict_false_bq_ext,
                                                                            list_deleted_sla, dict_false_sla, op_all,
                                                                            dict_all_sla, dict_norm_sla)
    dict_false_bq_tc, list_deleted_sla, dict_false_sla = proverka_podschet(dict_id_bq_tc, dict_false_bq_tc,
                                                                           list_deleted_sla, dict_false_sla, op_all,
                                                                           dict_all_sla, dict_norm_sla)
    # сейчас platform_error = rf_error = 0
    # заапрувили с Султаном, так как за историю сборки ручных отчетов их ни разу не было
    platform_error = number_platform_error()
    rf_error = number_rf_error()
    list_sla_reason = [platform_error, rf_error]

    data_sla_detail = operator_fsla(dict_false_sla, dict_all_sla, dict_id_tc_tot, dict_id_bq_ext, dict_id_bq_tc,
                                    check_sla_from_db, db_sla_dict_ops)
    return dict_false_tc_tot, dict_false_bq_ext, dict_false_bq_tc, \
           list_deleted_sla, dict_false_sla, list_sla_reason, data_sla_detail
