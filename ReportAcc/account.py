import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import calendar
from ReportMain import table, dates
import connection
import settings
from ReportAcc import operations_acc, formulas_acc

path = settings.path_acc
path_sla = settings.path_acc_sla
path_etl = settings.path_acc_etl

oper_1 = operations_acc.oper1
oper_2 = operations_acc.oper2
oper_3 = operations_acc.oper3
oper_4 = operations_acc.oper4
dict_sections = operations_acc.dict_sections
chat = operations_acc.chatnames
oper_n_a = operations_acc.oper_without_sla
dict_point_acc = operations_acc.dict_acc_point
oper_all = np.append(oper_1, np.append(oper_2, np.append(oper_3, oper_4)))


def query_table(reqid):
    query = ''' 
    SELECT 
        r.number_of_operations_done,
        r.date_requested, 
        rs.link,
        rs.chat_name,
        rs.requester_name
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON r."id" = rs.request_id
    WHERE r."id" = {}'''.format(reqid)
    return query


def dict_ids_to_data(conn, dictionary, customer, done_not_done):
    rows = []
    for key in dictionary.keys():
        ids_list = dictionary[key]['ids_list']
        section = dict_sections.get(key)
        operation_name = key.replace("'", "")
        if len(ids_list) != 0:
            for ids in ids_list:
                cursor = conn.cursor()
                cursor.execute(query_table(ids))
                res = cursor.fetchall()
                done = res[0][0]
                date_requested = res[0][1]
                link = res[0][2]
                chat_name = res[0][3]
                requester_name = res[0][4]
                #
                if done is None:
                    done = 1
                # Points
                if done_not_done == 'Not done':
                    point = 1
                else:
                    if customer in ['tc', 'bq_tc']:
                        point = int(done) * dict_point_acc[key]
                    elif customer == 'bq_ext':
                        if key in ["'Onchain confirmation'", "'Offchain confirmation'",
                                   "'Convert-to-USDT20 confirmation'"]:
                            point = 1
                        else:
                            point = int(done) * dict_point_acc[key]
                    else:
                        point = int(done) * dict_point_acc[key]

                rows += [[
                    ids, customer, section,
                    operation_name,
                    done_not_done, '-',
                    done, point,
                    date_requested, link, chat_name, requester_name
                ]]
    return rows


def points_last_week(date_start, date_stop):
    if (date_stop - date_start).days > 26:
        if date_start.month == 1:
            year = date_start.year - 1
            date_1 = datetime(year, 12, 1)
            date_2 = datetime(year, 12, 31)
        else:
            year = date_start.year
            month = date_start.month - 1
            date_1 = datetime(year, month, 1)
            date_2 = datetime(year, month, calendar.monthrange(year, month)[1])
    else:
        date_1 = (date_start - timedelta(days=7))
        date_2 = (date_stop - timedelta(days=7))
    prev_filename = dates.name_date_to_filename("accounts", date_1, date_2)
    points_last = dict.fromkeys(oper_all)
    for operation in oper_all:
        points_last[operation] = {
            'Total': 0,
            "TC": 0,
            'BQ': 0,
            'BQ-TC': 0,
            'BQ-EX': 0
        }
    try:
        fileopen = open(path + prev_filename, 'r')
    except IOError as e:
        print("Нет файла", prev_filename)
    else:
        with fileopen:
            data = pd.read_csv(path + prev_filename, header=0)
            data_points = data[['Red operations', 'Points', 'TC Points', 'BQ Points', 'BQ-TC Points', 'BQ-EX Points']]
            for operation in oper_all:
                if operation in data_points['Red operations'].values:
                    total = int(data_points[data_points['Red operations'] == operation]['Points'])
                    tc = int(data_points[data_points['Red operations'] == operation]['TC Points'])
                    bq = int(data_points[data_points['Red operations'] == operation]['BQ Points'])
                    bq_tc = int(data_points[data_points['Red operations'] == operation]['BQ-TC Points'])
                    bq_ext = int(data_points[data_points['Red operations'] == operation]['BQ-EX Points'])
                    points_last[operation] = {
                        'Total': total,
                        "TC": tc,
                        'BQ': bq,
                        'BQ-TC': bq_tc,
                        'BQ-EX': bq_ext
                    }
    return points_last


def dict_sum(dictionary, operations):
    summa = 0
    for item_id in operations:
        if dictionary[item_id] == "N/A":
            summa += 0
        else:
            summa += dictionary[item_id]
    return summa


def title_table_new(section):
    row = [
        [section, "Total req", "Total op", "Done 0", "Points", "Points_d",
         "SLA op", "SLA %",
         "TC req", "TC op", "TC Done 0", "TC Points", "TC Points_d", "TC sla", "Tc sla %",
         "BQ req", "BQ op", "BQ Done 0", "BQ Points", "BQ Points_d", "BQ sla", "BQ sla %",
         "BQ-TC req", "BQ-TC op", "BQ-TC Done 0", "BQ-TC Points", "BQ-TC Points_d", "BQ-TC sla", "BQ-TC sla %",
         "BQ-EX req", "BQ-EX op", "BQ-EX Done 0", "BQ-EX Points", "BQ-EX Points_d", "BQ-EX sla", "BQ-EX sla %"]]
    return row


def insert_data_rows(
        oper_num, dict_total, dict_total_done0, dict_total_point, dict_points_last,
        dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
        dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
        dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
        dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
        dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
        dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
):
    data_rows = [
        [op_i, dict_total[op_i]['req'], dict_total[op_i]['sum'], dict_total_done0[op_i]['sum'],
         dict_total_point[op_i], dict_points_last[op_i]['Total'],
         dict_total_sla[op_i], dict_tot_sla_proc[op_i],
         dict_total_tc[op_i]['req'], dict_total_tc[op_i]['sum'], dict_total_tc_done0[op_i]['sum'],
         dict_total_tc_point[op_i], dict_points_last[op_i]['TC'],
         dict_false_tc_tot[op_i], dict_tot_tc_proc[op_i],
         dict_total_bq[op_i]['req'], dict_total_bq[op_i]['sum'], dict_total_bq_done0[op_i]['sum'],
         dict_total_bq_point[op_i], dict_points_last[op_i]['BQ'],
         dict_false_bq_tot[op_i], dict_tot_bq_proc[op_i],
         dict_bq_tc[op_i]['req'], dict_bq_tc[op_i]['sum'], dict_bq_tc_done0[op_i]['sum'],
         dict_bq_tc_point[op_i], dict_points_last[op_i]['BQ-TC'],
         dict_false_bq_tc[op_i], dict_bq_tc_proc[op_i],
         dict_bq_ext[op_i]['req'], dict_bq_ext[op_i]['sum'], dict_bq_ext_done0[op_i]['sum'],
         dict_bq_ext_point[op_i], dict_points_last[op_i]['BQ-EX'],
         dict_false_bq_ext[op_i], dict_bq_ext_proc[op_i]]
        for op_i in oper_num]
    return data_rows


def insert_data_total(
        oper_num, dict_total, dict_total_done0, dict_total_point, dict_points_last,
        dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
        dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
        dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
        dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
        dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
        dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
):
    data_total = [["Total",
                   sum(dict_total[ind]['req'] for ind in oper_num),
                   sum(dict_total[ind]['sum'] for ind in oper_num),
                   sum(dict_total_done0[ind]['sum'] for ind in oper_num),
                   sum(dict_total_point[ind] for ind in oper_num),
                   sum(dict_points_last[ind]['Total'] for ind in oper_num),
                   dict_sum(dict_total_sla, oper_num), dict_sum(dict_tot_sla_proc, oper_num),
                   sum(dict_total_tc[ind]['req'] for ind in oper_num),
                   sum(dict_total_tc[ind]['sum'] for ind in oper_num),
                   sum(dict_total_tc_done0[ind]['sum'] for ind in oper_num),
                   sum(dict_total_tc_point[ind] for ind in oper_num),
                   sum(dict_points_last[ind]['TC'] for ind in oper_num),
                   dict_sum(dict_false_tc_tot, oper_num), dict_sum(dict_tot_tc_proc, oper_num),
                   sum(dict_total_bq[ind]['req'] for ind in oper_num),
                   sum(dict_total_bq[ind]['sum'] for ind in oper_num),
                   sum(dict_total_bq_done0[ind]['sum'] for ind in oper_num),
                   sum(dict_total_bq_point[ind] for ind in oper_num),
                   sum(dict_points_last[ind]['BQ'] for ind in oper_num),
                   dict_sum(dict_false_bq_tot, oper_num), dict_sum(dict_tot_bq_proc, oper_num),
                   sum(dict_bq_tc[ind]['req'] for ind in oper_num),
                   sum(dict_bq_tc[ind]['sum'] for ind in oper_num),
                   sum(dict_bq_tc_done0[ind]['sum'] for ind in oper_num),
                   sum(dict_bq_tc_point[ind] for ind in oper_num),
                   sum(dict_points_last[ind]['BQ-TC'] for ind in oper_num),
                   dict_sum(dict_false_bq_tc, oper_num), dict_sum(dict_bq_tc_proc, oper_num),
                   sum(dict_bq_ext[ind]['req'] for ind in oper_num),
                   sum(dict_bq_ext[ind]['sum'] for ind in oper_num),
                   sum(dict_bq_ext_done0[ind]['sum'] for ind in oper_num),
                   sum(dict_bq_ext_point[ind] for ind in oper_num),
                   sum(dict_points_last[ind]['BQ-EX'] for ind in oper_num),
                   dict_sum(dict_false_bq_ext, oper_num), dict_sum(dict_bq_ext_proc, oper_num)]]
    return data_total


def generate_rows(data_i):
    rows_i = [
        data_i[0]
    ]
    for i in range(1, len(data_i)):
        rows_i += [data_i[i]]
    print(table.pretty_table(rows_i))
    print("---")
    return rows_i


def pop0(rows_list):
    for i in range(0, len(rows_list)):
        rows_list[i].pop(0)
    return rows_list


def print_to_file(data, file_name):
    for index in range(0, len(data)):
        print(*data[index], file=file_name, sep=",")
    print(" ", file=file_name, sep=",")
    return 1


def calculate_all(
        filename, transf_filename,
        dict_total, dict_total_tc, dict_total_bq, dict_bq_ext, dict_bq_tc,
        dict_total_done0, dict_total_tc_done0, dict_total_bq_done0, dict_bq_ext_done0, dict_bq_tc_done0,
        dict_false_tc_tot, dict_false_bq_ext, dict_false_bq_tc, list_deleted_sla, dict_false_sla,
        list_sla_reason, data_sla_detail, platform_error, rf_error,
        dict_total_point, dict_points_last, dict_total_tc_point, dict_total_bq_point, dict_bq_tc_point,
        dict_bq_ext_point
):
    dict_false_bq_tot = dict.fromkeys(oper_all)
    dict_total_sla = dict.fromkeys(oper_all)
    for item in oper_all:
        dict_total_sla[item] = dict_false_tc_tot[item] + dict_false_bq_ext[item] + dict_false_bq_tc[item]
        dict_false_bq_tot[item] = dict_false_bq_ext[item] + dict_false_bq_tc[item]

    # создаю переменные для расчета сла
    sum_sla_tot = sum(dict_total[item]['sum'] for item in oper_all) - \
                  sum(dict_total[operation]['sum'] for operation in oper_n_a)

    gr_tot_tc_req = sum(dict_total_tc[item]['req'] for item in oper_all)
    gr_tot_tc_sum = sum(dict_total_tc[item]['sum'] for item in oper_all)
    sum_sla_tc = gr_tot_tc_sum - sum(dict_total_tc[operation]['sum'] for operation in oper_n_a)

    gr_tot_bq_req = sum(dict_total_bq[item]['req'] for item in oper_all)
    gr_tot_bq_sum = sum(dict_total_bq[item]['sum'] for item in oper_all)
    sum_sla_bq = gr_tot_bq_sum - sum(dict_total_bq[operation]['sum'] for operation in oper_n_a)

    gr_bq_tc_req = sum(dict_bq_tc[item]['req'] for item in oper_all)
    gr_bq_tc_sum = sum(dict_bq_tc[item]['sum'] for item in oper_all)
    sum_sla_bq_tc = gr_bq_tc_sum - sum(dict_bq_tc[operation]['sum'] for operation in oper_n_a)

    gr_bq_ext_req = sum(dict_bq_ext[item]['req'] for item in oper_all)
    gr_bq_ext_sum = sum(dict_bq_ext[item]['sum'] for item in oper_all)
    sum_sla_bq_ext = gr_bq_ext_sum - sum(dict_bq_ext[operation]['sum'] for operation in oper_n_a)

    # проценты в словари
    dict_tot_sla_proc = dict.fromkeys(oper_all)
    dict_tot_tc_proc = dict.fromkeys(oper_all)
    dict_tot_bq_proc = dict.fromkeys(oper_all)
    dict_bq_tc_proc = dict.fromkeys(oper_all)
    dict_bq_ext_proc = dict.fromkeys(oper_all)

    for oper in oper_all:
        dict_tot_sla_proc[oper] = round(dict_total_sla[oper] / (sum_sla_tot + 1e-5), 3)
        dict_tot_tc_proc[oper] = round(dict_false_tc_tot[oper] / (sum_sla_tc + 1e-5), 3)
        dict_tot_bq_proc[oper] = round((dict_false_bq_ext[oper] + dict_false_bq_tc[oper]) / (sum_sla_bq + 1e-5), 3)
        dict_bq_tc_proc[oper] = round(dict_false_bq_tc[oper] / (sum_sla_bq_tc + 1e-5), 3)
        dict_bq_ext_proc[oper] = round(dict_false_bq_ext[oper] / (sum_sla_bq_ext + 1e-5), 3)

    # Заполнение словарей N/A для sla
    for oper in oper_n_a:
        dict_total_sla[oper] = "N/A"
        dict_tot_sla_proc[oper] = "N/A"
        dict_false_tc_tot[oper] = "N/A"
        dict_tot_tc_proc[oper] = "N/A"
        dict_false_bq_tc[oper] = "N/A"
        dict_bq_tc_proc[oper] = "N/A"
        dict_false_bq_tot[oper] = "N/A"
        dict_tot_bq_proc[oper] = "N/A"
        dict_false_bq_ext[oper] = "N/A"
        dict_bq_ext_proc[oper] = "N/A"

    data_1 = title_table_new("Red operations")
    data_1 += insert_data_rows(oper_1, dict_total, dict_total_done0, dict_total_point, dict_points_last,
                               dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
                               dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
                               dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
                               dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
                               dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
                               dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
                               )
    data_1 += insert_data_total(oper_1, dict_total, dict_total_done0, dict_total_point, dict_points_last,
                                dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
                                dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
                                dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
                                dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
                                dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
                                dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
                                )
    rows_1 = generate_rows(data_1)

    data_2 = title_table_new("Yellow operations")
    data_2 += insert_data_rows(oper_2, dict_total, dict_total_done0, dict_total_point, dict_points_last,
                               dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
                               dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
                               dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
                               dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
                               dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
                               dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
                               )
    data_2 += insert_data_total(oper_2, dict_total, dict_total_done0, dict_total_point, dict_points_last,
                                dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
                                dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
                                dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
                                dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
                                dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
                                dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
                                )
    rows_2 = generate_rows(data_2)

    data_3 = title_table_new("Green operations")
    data_3 += insert_data_rows(oper_3, dict_total, dict_total_done0, dict_total_point, dict_points_last,
                               dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
                               dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
                               dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
                               dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
                               dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
                               dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
                               )
    data_3 += insert_data_total(oper_3, dict_total, dict_total_done0, dict_total_point, dict_points_last,
                                dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
                                dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
                                dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
                                dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
                                dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
                                dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
                                )
    rows_3 = generate_rows(data_3)

    data_4 = title_table_new("Orchestator operations")
    data_4 += insert_data_rows(oper_4, dict_total, dict_total_done0, dict_total_point, dict_points_last,
                               dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
                               dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
                               dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
                               dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
                               dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
                               dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
                               )
    data_4 += insert_data_total(oper_4, dict_total, dict_total_done0, dict_total_point, dict_points_last,
                                dict_total_sla, dict_tot_sla_proc, dict_total_tc, dict_total_tc_done0,
                                dict_total_tc_point, dict_false_tc_tot, dict_tot_tc_proc,
                                dict_total_bq, dict_total_bq_done0, dict_total_bq_point,
                                dict_false_bq_tot, dict_tot_bq_proc, dict_bq_tc, dict_bq_tc_done0,
                                dict_bq_tc_point, dict_false_bq_tc, dict_bq_ext, dict_bq_ext_done0,
                                dict_bq_ext_point, dict_false_bq_ext, dict_bq_ext_proc, dict_bq_tc_proc
                                )
    rows_4 = generate_rows(data_4)

    # Grand Total
    grand_tot_total = [
        sum(dict_total[item]['req'] for item in oper_all),
        sum(dict_total[item]['sum'] for item in oper_all),
        sum(dict_total_done0[item]['sum'] for item in oper_all),
        sum(dict_total_point[item] for item in oper_all),
        sum(dict_points_last[item]['Total'] for item in oper_all),
        dict_sum(dict_total_sla, oper_all), dict_sum(dict_tot_sla_proc, oper_all)
    ]
    grand_tot_tc = [
        gr_tot_tc_req,
        gr_tot_tc_sum,
        sum(dict_total_tc_done0[item]['sum'] for item in oper_all),
        sum(dict_total_tc_point[item] for item in oper_all),
        sum(dict_points_last[item]['TC'] for item in oper_all),
        dict_sum(dict_false_tc_tot, oper_all), dict_sum(dict_tot_tc_proc, oper_all),

    ]
    grand_tot_bq = [
        gr_tot_bq_req,
        gr_tot_bq_sum,
        sum(dict_total_bq_done0[item]['sum'] for item in oper_all),
        sum(dict_total_bq_point[item] for item in oper_all),
        sum(dict_points_last[item]['BQ'] for item in oper_all),
        dict_sum(dict_false_bq_tot, oper_all), dict_sum(dict_tot_bq_proc, oper_all),

    ]
    grand_tot_bq_tc = [
        gr_bq_tc_req,
        gr_bq_tc_sum,
        sum(dict_bq_tc_done0[item]['sum'] for item in oper_all),
        sum(dict_bq_tc_point[item] for item in oper_all),
        sum(dict_points_last[item]['BQ-TC'] for item in oper_all),
        dict_sum(dict_false_bq_tc, oper_all), dict_sum(dict_bq_tc_proc, oper_all),

    ]
    grand_tot_bq_ext = [
        gr_bq_ext_req,
        gr_bq_ext_sum,
        sum(dict_bq_ext_done0[item]['sum'] for item in oper_all),
        sum(dict_bq_ext_point[item] for item in oper_all),
        sum(dict_points_last[item]['BQ-EX'] for item in oper_all),
        dict_sum(dict_false_bq_ext, oper_all), dict_sum(dict_bq_ext_proc, oper_all)
    ]

    rows_6 = title_table_new("                     ")
    rows_6 += [
        ["Grand total          "] + grand_tot_total + grand_tot_tc + grand_tot_bq + grand_tot_bq_tc + grand_tot_bq_ext
    ]

    print(table.pretty_table(rows_6))
    print("---")

    # ---------------------------------------------------------------------------------------------------------------------
    data_7 = [
        ["False SLA",
         "Req", "Op", "", "", "", "Total op", "Total %",
         "", "", "", "", "", "TC op", "TC %",
         "", "", "", "", "", "BQ op", "BQ %",
         "", "", "", "", "", "BQ(TC) op", "BQ(TC) %",
         "", "", "", "", "", "BQ(EXT) op", "BQ(EXT) %"],
        ["Ops exceed sla time",
         # Total
         len(list(dict_false_sla.keys())), dict_sum(dict_total_sla, oper_all), '', '', '',
         dict_sum(dict_total_sla, oper_all), dict_sum(dict_tot_sla_proc, oper_all),
         '', '', '', '', '', dict_sum(dict_false_tc_tot, oper_all), dict_sum(dict_tot_tc_proc, oper_all),
         '', '', '', '', '', dict_sum(dict_false_bq_tot, oper_all), dict_sum(dict_tot_bq_proc, oper_all),
         '', '', '', '', '', dict_sum(dict_false_bq_tc, oper_all), dict_sum(dict_bq_tc_proc, oper_all),
         '', '', '', '', '', dict_sum(dict_false_bq_ext, oper_all), dict_sum(dict_bq_ext_proc, oper_all)
         ],
        ["Platform error",
         platform_error, platform_error, '', '', '', 0, 0,
         '', '', '', '', '', 0, 0,
         '', '', '', '', '', 0, 0,
         '', '', '', '', '', 0, 0,
         '', '', '', '', '', 0, 0],
        ["RF error",
         rf_error, rf_error, '', '', '', 0, 0,
         '', '', '', '', '', 0, 0,
         '', '', '', '', '', 0, 0,
         '', '', '', '', '', 0, 0,
         '', '', '', '', '', 0, 0
         ]
    ]
    rows_7 = generate_rows(data_7)
    # ---------------------------------------------------------------------------------------------------------------------
    from ReportAcc import acc_tc_bq

    rows_total_tr, rows_total_sla, rows_total_grand = acc_tc_bq.tc_rows(dict_sum(dict_total_sla, oper_all),
                                                                        sum_sla_tot, grand_tot_total, transf_filename)
    rows_tc_tr, rows_tc_sla, rows_tc_grand = acc_tc_bq.tc_rows(dict_sum(dict_false_tc_tot, oper_all),
                                                               sum_sla_tc, grand_tot_tc, transf_filename)
    rows_bq_sla, rows_bq_grand = acc_tc_bq.bq_rows(dict_sum(dict_false_bq_tot, oper_all),
                                                   sum_sla_bq, grand_tot_bq)

    rows_tc_tr = pop0(rows_tc_tr)
    rows_tc_sla = pop0(rows_tc_sla)
    rows_bq_sla = pop0(rows_bq_sla)
    rows_tc_grand = pop0(rows_tc_grand)
    rows_bq_grand = pop0(rows_bq_grand)
    rows_transfers = [rows_total_tr[i] + rows_tc_tr[i] for i in range(0, len(rows_tc_tr))]
    rows_sla = [rows_total_sla[i] + rows_tc_sla[i] + rows_bq_sla[i] for i in range(0, len(rows_tc_sla))]
    rows_grand = [rows_total_grand[i] + rows_tc_grand[i] + rows_bq_grand[i] for i in range(0, len(rows_tc_grand))]

    account_rows = [rows_1, rows_2, rows_3, rows_4, rows_transfers, rows_sla, rows_grand]

    data_sla_acc = [
        ["Deleted id=", *list_deleted_sla],
        # ["False SLA id=", list(dict_false_sla.keys())],
        ["Operators from False SLA:"]
    ]
    data_sla_acc += data_sla_detail

    # Запись  в файл
    print("Filename is", filename)

    with open(path + filename, 'w') as file:
        for row in account_rows:
            print_to_file(row, file)

    # запись сла в файл
    with open(path_sla + "sla_" + filename, 'w') as file:
        print_to_file(data_sla_acc, file)
    return 1


def main(date, date_start, date_stop, month_dt, filename, transf_filename):
    conn = connection.cred(settings.db_local_vm)

    print("Get data from DB")
    dict_total_tc, dict_total_bq, dict_bq_ext, dict_bq_tc, dict_total, \
        dict_total_tc_done0, dict_total_bq_done0, dict_bq_ext_done0, dict_bq_tc_done0, \
        dict_total_done0 = formulas_acc.zapolni_dict_acc(conn, date)

    print("Analytics types and points")
    # TC - dict_total_tc
    rows_tc_total = dict_ids_to_data(conn, dict_total_tc, 'tc', 'Done')
    rows_tc_total_0 = dict_ids_to_data(conn, dict_total_tc_done0, 'tc', 'Not done')

    # BQ (TC) - dict_bq_tc
    rows_bq_tc_total = dict_ids_to_data(conn, dict_bq_tc, 'bq_tc', 'Done')
    rows_bq_tc_total_0 = dict_ids_to_data(conn, dict_bq_tc_done0, 'bq_tc', 'Not done')

    # BQ (EXT) - dict_bq_ext
    rows_bq_ext_total = dict_ids_to_data(conn, dict_bq_ext, 'bq_ext', 'Done')
    rows_bq_ext_total_0 = dict_ids_to_data(conn, dict_bq_ext_done0, 'bq_ext', 'Not done')

    data_raw = (
            rows_tc_total + rows_tc_total_0 +
            rows_bq_tc_total + rows_bq_tc_total_0 +
            rows_bq_ext_total + rows_bq_ext_total_0
    )

    df = pd.DataFrame(data_raw, columns=['id', 'customer', 'section',
                                         'operation_name',
                                         'done_not_done', 'not_done_type',
                                         'number_done', 'point',
                                         'date_requested', 'link', 'chat_name', 'requester_name'
                                         ])

    # поинты главной таблицы
    dict_total_tc_point = dict.fromkeys(oper_all)
    dict_total_bq_point = dict.fromkeys(oper_all)
    dict_bq_tc_point = dict.fromkeys(oper_all)
    dict_bq_ext_point = dict.fromkeys(oper_all)
    dict_total_point = dict.fromkeys(oper_all)

    for oper in oper_all:
        dict_total_tc_point[oper] = dict_total_tc[oper]['sum'] * dict_point_acc[oper] + dict_total_tc_done0[oper]['sum']
        dict_bq_tc_point[oper] = dict_bq_tc[oper]['sum'] * dict_point_acc[oper] + dict_bq_tc_done0[oper]['sum']
        if oper in ["'Onchain confirmation'", "'Offchain confirmation'", "'Convert-to-USDT20 confirmation'"]:
            dict_total_bq_point[oper] = dict_total_bq[oper]['sum'] * 1 + dict_total_bq_done0[oper]['sum']
            dict_bq_ext_point[oper] = dict_bq_ext[oper]['sum'] * 1 + dict_bq_ext_done0[oper]['sum']
        else:
            dict_total_bq_point[oper] = dict_total_bq[oper]['sum'] * dict_point_acc[oper] + dict_total_bq_done0[oper][
                'sum']
            dict_bq_ext_point[oper] = dict_bq_ext[oper]['sum'] * dict_point_acc[oper] + dict_bq_ext_done0[oper]['sum']
        dict_total_point[oper] = dict_total_tc_point[oper] + dict_total_bq_point[oper]

    # поинты за прошлую неделю
    dict_points_last = points_last_week(date_start, date_stop)

    for oper in oper_all:
        dict_points_last[oper]['Total'] = dict_total_point[oper] - dict_points_last[oper]['Total']
        dict_points_last[oper]['TC'] = dict_total_tc_point[oper] - dict_points_last[oper]['TC']
        dict_points_last[oper]['BQ'] = dict_total_bq_point[oper] - dict_points_last[oper]['BQ']
        dict_points_last[oper]['BQ-TC'] = dict_bq_tc_point[oper] - dict_points_last[oper]['BQ-TC']
        dict_points_last[oper]['BQ-EX'] = dict_bq_ext_point[oper] - dict_points_last[oper]['BQ-EX']

    print('Start evaluating sla')
    from ReportAcc import sla_acc

    dict_false_tc_tot, dict_false_bq_ext, dict_false_bq_tc, \
        list_deleted_sla, dict_false_sla, list_sla_reason, data_sla_detail = sla_acc.final_result(conn, date,
                                                                                                  oper_all,
                                                                                                  dict_total_tc,
                                                                                                  dict_total_bq,
                                                                                                  dict_bq_ext,
                                                                                                  dict_bq_tc)

    platform_error = list_sla_reason[0]
    rf_error = list_sla_reason[1]

    # Создание файла с детализацией отчета (ETL)
    df_sla = pd.DataFrame(data_sla_detail[1:], columns=data_sla_detail[0])
    df_final = df.merge(df_sla, how='left', on='id', suffixes=(None, 'sla_'))

    df_final['month_dt'] = month_dt
    df_final['report_name'] = 'accounts'
    df_final['date_requested'] = df_final['date_requested'] + pd.Timedelta(hours=3)
    print(df_final.columns)

    # запись ETL в файл
    df_final.to_csv(path_etl + "etl_" + filename.replace('.txt', '.csv'),
                    columns=settings.etl_final_columns,
                    index=False)

    conn.close()

    # Сборка данных для отчета
    calculate_all(
        filename, transf_filename,
        dict_total, dict_total_tc, dict_total_bq, dict_bq_ext, dict_bq_tc,
        dict_total_done0, dict_total_tc_done0, dict_total_bq_done0, dict_bq_ext_done0, dict_bq_tc_done0,
        dict_false_tc_tot, dict_false_bq_ext, dict_false_bq_tc, list_deleted_sla, dict_false_sla,
        list_sla_reason, data_sla_detail, platform_error, rf_error,
        dict_total_point, dict_points_last, dict_total_tc_point, dict_total_bq_point, dict_bq_tc_point,
        dict_bq_ext_point
    )
    return 1


# main(settings.date)
