import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import calendar
from ReportMain import table, dates, all_functions
import connection
import settings
from ReportTransf import operations_tr, formulas_tr

path = settings.path_transf
path_sla = settings.path_transf_sla
path_etl = settings.path_transf_etl

oper_am = operations_tr.oper_auto_manual
oper_cusmmo = operations_tr.oper_custom_mmops
oper_all = np.append(oper_am, oper_cusmmo)
oper_g = ['Auto', 'Auto-manual', 'Auto-manual STV', 'Manual', 'mmops', 'custom']
oper_sla = operations_tr.oper_sla_names
dict_point = operations_tr.dict_transf_point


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


def id_to_data_tr(conn, dictionary, oper_list, transf_type, type_nd):
    data = []
    for oper_n in oper_list:
        for reqid in dictionary[oper_n]:
            cursor = conn.cursor()
            cursor.execute(query_table(reqid))
            res = cursor.fetchall()
            done = res[0][0]
            date_requested = res[0][1]
            link = res[0][2]
            chat_name = res[0][3]
            requester_name = res[0][4]
            oper_real_nm = oper_n.replace("'", "")
            oper_service_nm = oper_real_nm + transf_type[0]
            # req = res[0][1]
            if type_nd == 'Cancel':
                nd_type = type_nd
            elif type_nd == 'Error':
                nd_type = type_nd
            else:
                nd_type = '-'
            if done is None:
                # это авто-трансфер
                point = 1 * dict_point[oper_service_nm]
            elif done == 0 and dict_point[oper_service_nm] != 0:
                point = 1
            else:
                point = done * dict_point[oper_service_nm]
            if done is None:
                done = 1
            done_not_done = 'Done' if done != 0 else 'Not done'
            not_done_type = '-' if done_not_done == 'Done' else nd_type
            data += [[reqid, oper_service_nm, oper_real_nm, transf_type[1],
                      done_not_done, not_done_type,
                      done, point,
                      date_requested, link, chat_name, requester_name
                      ]]
    return data


def points_last_week(date_start, date_stop, transf_filenm):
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
    # transf_filenm IN ('transfers', 'transfers_stv')
    prev_filename = dates.name_date_to_filename(transf_filenm, date_1, date_2)
    points_am = dict(zip(oper_am, [0] * len(oper_am)))
    points_m = dict(zip(oper_all, [0] * len(oper_all)))
    points_g = dict(zip(oper_g, [0] * len(oper_g)))
    try:
        fileopen = open(path + prev_filename, 'r')
    except IOError as e:
        print(e)
        print("Нет файла", prev_filename)
    else:
        with fileopen:
            data = pd.read_csv(path + prev_filename, header=0)
            data_points = data[['Name', 'Can', 'Point']]

            man_ind = data_points.index[data_points['Name'] == 'Name-m'].tolist()[0]
            gr_ind = data_points.index[data_points['Name'] == 'Name-g'].tolist()[0]
            fsla_ind = data_points.index[data_points['Name'] == 'False SLA'].tolist()[0]
            for ind in range(0, man_ind - 1):
                points_am[data_points['Name'][ind]] = int(data_points['Point'][ind])
            for ind in range(man_ind + 1, gr_ind - 1):
                points_m[data_points['Name'][ind]] = int(data_points['Point'][ind])
            for ind in range(gr_ind + 1, fsla_ind - 1):
                points_g[data_points['Name'][ind]] = int(data_points['Can'][ind])
    return points_am, points_m, points_g


def oper_construct(row_name):
    case = {
        'Auto': 'a',
        'Auto-manual': 'am',
        'Auto-manual STV': 'am',
        'Manual': 'm'
    }
    name = case[row_name]
    if row_name == 'Auto-manual STV':
        oper_list = [x.replace("'", "") + '-{}'.format(name) for x in operations_tr.oper_auto_manual if ' stv' in x]
    elif row_name == 'Auto-manual':
        oper_list = [x.replace("'", "") + '-{}'.format(name) for x in operations_tr.oper_auto_manual if ' stv' not in x]
    else:
        oper_list = [x.replace("'", "") + '-{}'.format(name) for x in operations_tr.oper_auto_manual]
    return oper_list


def get_info(row_name, dict_grand_datas):
    data_check = dict_grand_datas[row_name]
    requests = len(data_check)
    done_sum = data_check[(data_check['number_done'] != 0)]['number_done'].sum()
    if row_name == 'mmops':
        done_sum_sla = data_check[(data_check['operation'] == 'mmops-m') &
                                  (data_check['number_done'] != 0)]['number_done'].sum()
    else:
        done_sum_sla = done_sum
    not_done_sum = len(data_check[(data_check['number_done'] == 0) & (data_check['not_done_type'] != "-")])
    operations = done_sum + not_done_sum
    points = data_check['point'].sum()
    return requests, operations, done_sum, done_sum_sla, not_done_sum, points


def calculate_requests_data(date_start, date_stop, df, transfers_type):
    """
    Расчет всех данных для сохранения в файл и далее в pdf
    :param date_start: Дата старта
    :param date_stop: Дата завершения
    :param df: Датафрейм всех трансферов / часть с STV
    :param transfers_type: ('transfers', 'transfers_stv')
    :return:
    """
    am_req, am_oper, am_a, am_m, am_c, am_e, am_p, am_p_d = [dict.fromkeys(oper_am) for _ in range(8)]
    m_req, m_oper, m_m, m_b, m_c, m_e, m_p, m_p_d = [dict.fromkeys(oper_all) for _ in range(8)]
    g_req, g_oper, g_suc, g_suc_sla, g_0, g_p, g_p_d, g_sla, g_sla_proc = [dict.fromkeys(oper_g) for _ in range(9)]

    # Заполнение раздела Auto-Manual
    for operation in oper_am:
        i = operation.replace("'", '').replace("mod", '')
        req = df[(df['operation'].isin(['mod{}-a'.format(i), 'mod{}-am'.format(i)]))]
        auto = df[(df['operation'].isin(['mod{}-a'.format(i)])) & (df['number_done'] != 0)]
        am = df[(df['operation'].isin(['mod{}-am'.format(i)])) & (df['number_done'] != 0)]
        d_0 = df[(df['operation'].isin(['mod{}-a'.format(i), 'mod{}-am'.format(i)])) & (df['number_done'] == 0)]
        # уникальных реквест id
        am_req[operation] = len(req)
        am_a[operation] = auto['number_done'].sum()
        am_m[operation] = am['number_done'].sum()
        am_c[operation] = len(d_0[d_0['not_done_type'] == 'Cancel'])
        am_e[operation] = len(d_0[d_0['not_done_type'] == 'Error'])
        am_p[operation] = req['point'].sum()
        am_oper[operation] = am_a[operation] + am_m[operation] + am_c[operation] + am_e[operation]

    # Заполнение раздела Manual
    for operation in oper_all:
        if operation == "'mmops'":
            oper_name = [operation.replace("'", '') + '-m', operation.replace("'", '') + '-a']
            data_bot = df[(df['operation'].isin([oper_name[1]])) & (df['number_done'] != 0)]
            m_b[operation] = data_bot['number_done'].sum()
        else:
            oper_name = [operation.replace("'", '') + '-m']
            m_b[operation] = '-'
        data_req = df[(df['operation'].isin(oper_name))]
        data_suc = df[(df['operation'].isin([oper_name[0]])) & (df['number_done'] != 0)]
        data_0 = df[(df['operation'].isin([oper_name[0]])) & (df['number_done'] == 0)]
        m_req[operation] = len(data_req)
        m_m[operation] = data_suc['number_done'].sum()
        m_c[operation] = len(data_0[data_0['not_done_type'] == 'Cancel'])
        m_e[operation] = len(data_0[data_0['not_done_type'] == 'Error'])
        m_p[operation] = data_req['point'].sum()
        if operation == "'mmops'":
            m_oper[operation] = m_m[operation] + m_b[operation] + m_c[operation] + m_e[operation]
        else:
            m_oper[operation] = m_m[operation] + m_c[operation] + m_e[operation]

    # Заполнение раздела Grand Total
    dict_grand_datas = dict.fromkeys(oper_g)
    for rowname in oper_g:
        if rowname == 'mmops':
            new_name = [rowname + '-m', rowname + '-a']
            dict_grand_datas[rowname] = df[(df['operation'].isin(new_name))]
        elif rowname == 'custom':
            new_name = [rowname + '-m']
            dict_grand_datas[rowname] = df[(df['operation'].isin(new_name))]
        else:
            dict_grand_datas[rowname] = df[(df['operation'].isin(oper_construct(rowname)))]

    # Заполнение раздела Grand Total
    for rowname in oper_g:
        g_req[rowname], g_oper[rowname], g_suc[rowname], g_suc_sla[rowname], g_0[rowname], g_p[rowname] = get_info(
            rowname, dict_grand_datas)

    # Поинты за прошлый период
    points_am_oper, points_m_oper, points_g_oper = points_last_week(
        date_start, date_stop,
        # transfers_type IN ('transfers', 'transfers_stv')
        transfers_type)

    # Дельты поинтов
    for op_i in oper_am:
        am_p_d[op_i] = am_p[op_i] - points_am_oper[op_i]
    for op_i in oper_all:
        m_p_d[op_i] = m_p[op_i] - points_m_oper[op_i]
    for op_i in oper_g:
        g_p_d[op_i] = g_p[op_i] - points_g_oper[op_i]
    return (am_req, am_oper, am_a, am_m, am_c, am_e, am_p, am_p_d,
            m_req, m_oper, m_m, m_b, m_c, m_e, m_p, m_p_d,
            g_req, g_oper, g_suc, g_suc_sla, g_0, g_p, g_p_d, g_sla, g_sla_proc)


def calculate_sla_data(df, g_sla, g_suc_sla, g_sla_proc):
    # Заполнение разбивки по сла
    df_sla_calc = df[~df['is_exc'].isnull()]

    cond_exc = (df_sla_calc['is_exc'] == 'y')
    cond_ops = (df_sla_calc['Reason'] == 'ops')
    cond_add = (df_sla_calc['Reason'] == 'add_req')
    cond_orch = (df_sla_calc['Reason'] == 'orch_lag')

    cond_am = (df_sla_calc['section'] == 'auto-manual') & (~df_sla_calc['operation_name'].str.contains('stv', na=False))
    cond_am_stv = (df_sla_calc['section'] == 'auto-manual') & (df_sla_calc['operation_name'].str.contains('stv',
                                                                                                          na=False))
    cond_m = (df_sla_calc['section'] == 'manual') & (~df_sla_calc['operation_name'].isin(['mmops', 'custom']))
    cond_mmo = (df_sla_calc['section'] == 'manual') & (df_sla_calc['operation_name'] == 'mmops')
    cond_cus = (df_sla_calc['section'] == 'manual') & (df_sla_calc['operation_name'] == 'custom')

    sla_ops_req = len(df_sla_calc[cond_exc & cond_ops])
    sla_ops_sum = sum(df_sla_calc[cond_exc & cond_ops]['number_done'])

    sla_add_req = len(df_sla_calc[cond_exc & cond_add])
    sla_add_sum = sum(df_sla_calc[cond_exc & cond_add]['number_done'])

    sla_orch_req = len(df_sla_calc[cond_exc & cond_orch])
    sla_orch_sum = sum(df_sla_calc[cond_exc & cond_orch]['number_done'])

    am_sla = sum(df_sla_calc[cond_exc & cond_am]['number_done'])
    am_stv_sla = sum(df_sla_calc[cond_exc & cond_am_stv]['number_done'])
    m_sla = sum(df_sla_calc[cond_exc & cond_m]['number_done'])
    mmo_sla = sum(df_sla_calc[cond_exc & cond_mmo]['number_done'])
    cus_sla = sum(df_sla_calc[cond_exc & cond_cus]['number_done'])
    total_sla = sum(df_sla_calc[cond_exc]['number_done'])

    # заполнение гранд тотал
    g_sla['Auto'] = '-'
    g_sla['Auto-manual'] = am_sla
    g_sla['Auto-manual STV'] = am_stv_sla
    g_sla['Manual'] = m_sla
    g_sla['mmops'] = mmo_sla
    g_sla['custom'] = cus_sla
    all_sla = total_sla

    # сумма операций без авто и mmops бота
    sla_sum = sum(g_suc_sla[oper_g[i]] for i in range(1, len(oper_g)))
    # процент ops
    proc_ops = round(sla_ops_sum / (sla_sum + 1e-5), 3)
    g_sla_proc['Auto'] = '-'
    for i in range(1, len(oper_g)):
        g_sla_proc[oper_g[i]] = round(float(g_sla[oper_g[i]]) / (sla_sum + 1e-5), 3)
    # сумма процентов сла без авто
    all_sla_proc = sum(g_sla_proc[oper_g[i]] for i in range(1, len(oper_g)))
    str_sla = (str(round(all_sla_proc * 100, 1)).replace('.0', '')
               + '%' + ' ({}% by ops)'.format(round(proc_ops * 100, 1)))
    return (sla_ops_req, sla_ops_sum, sla_add_req, sla_add_sum, sla_orch_req, sla_orch_sum,
            sla_sum, all_sla_proc, str_sla, am_sla, m_sla, mmo_sla, cus_sla, all_sla, proc_ops)


def dict_sum(dictionary, operations):
    summa = 0
    for item_id in operations:
        if dictionary[item_id] == "-":
            summa += 0
        else:
            summa += dictionary[item_id]
    return summa


def calculate_final_data(
        df_sla_calc,
        am_req, am_oper, am_a, am_m, am_c, am_e, am_p, am_p_d,
        m_req, m_oper, m_m, m_b, m_c, m_e, m_p, m_p_d,
        g_req, g_oper, g_suc, g_0, g_p, g_p_d, g_sla, g_sla_proc,
        sla_ops_req, sla_ops_sum, sla_add_req, sla_add_sum, sla_orch_req, sla_orch_sum,
        sla_sum, all_sla_proc, str_sla,
        am_sla, m_sla, mmo_sla, cus_sla, all_sla, proc_ops,
        deleted_sla, list_deleted_sla, data_sla_detail
):
    # Раздел Auto-Manual
    data_am = [['Name', 'Req', 'Oper', 'Bot', 'Ops', 'Can', 'Err', 'Point', 'Point_d', 'SLA']]
    print('A-M')
    for operation in oper_am:
        data_am += [[operation, am_req[operation], am_oper[operation], am_a[operation], am_m[operation],
                     am_c[operation], am_e[operation], am_p[operation], am_p_d[operation],
                     sum(df_sla_calc[
                             (df_sla_calc['is_exc'] == 'y') &
                             (df_sla_calc['section'] == 'auto-manual') &
                             (df_sla_calc['operation_name'] == operation.replace("'", ''))]['number_done'])
                     ]]

    data_am += [['Total', sum(am_req.values()), sum(am_oper.values()), sum(am_a.values()), sum(am_m.values()),
                 sum(am_c.values()), sum(am_e.values()), sum(am_p.values()), sum(am_p_d.values()), am_sla]]

    rows_am = [
        data_am[0]
    ]
    for i in range(1, len(data_am)):
        rows_am += [data_am[i]]

    print(table.pretty_table(rows_am))
    print("---")

    # Раздел Manual
    data_m = [['Name-m', 'Req', 'Oper', 'Bot', 'Ops', 'Can', 'Err', 'Point', 'Point_d', 'SLA']]
    print('M')
    for operation in oper_all:
        data_m += [
            [operation, m_req[operation], m_oper[operation], m_b[operation], m_m[operation], m_c[operation],
             m_e[operation], m_p[operation], m_p_d[operation],
             sum(df_sla_calc[(df_sla_calc['is_exc'] == 'y') &
                             (df_sla_calc['section'] == 'manual') &
                             (df_sla_calc['operation_name'] == operation.replace("'", ''))]['number_done'])
             ]]

    data_m += [['Total', sum(m_req.values()), sum(m_oper.values()), dict_sum(m_b, oper_all), sum(m_m.values()),
                sum(m_c.values()), sum(m_e.values()), sum(m_p.values()), sum(m_p_d.values()),
                m_sla + mmo_sla + cus_sla]]

    rows_m = [
        data_m[0]
    ]
    for i in range(1, len(data_m)):
        rows_m += [data_m[i]]

    print(table.pretty_table(rows_m))
    print("---")

    # Раздел Grand Total
    grand_result = [['Name-g', 'Req', 'Oper', 'Suc', 'Done0', 'Point', 'Point_d', 'SLA', 'SLA%']]
    print('G')
    for operation in oper_g:
        grand_result += [[operation, g_req[operation], g_oper[operation], g_suc[operation], g_0[operation],
                          g_p[operation], g_p_d[operation], g_sla[operation], g_sla_proc[operation]]]

    grand_result += [['Total', sum(g_req.values()), sum(g_oper.values()), sum(g_suc.values()), sum(g_0.values()),
                      sum(g_p.values()), sum(g_p_d.values()), all_sla, str_sla]]

    rows_t = [
        grand_result[0]
    ]
    for i in range(1, len(grand_result)):
        rows_t += [grand_result[i]]

    print(table.pretty_table(rows_t))
    print("---")

    # Раздел FALSE SLA
    data_sla = [
        ["False SLA", "Req", "Oper", "FALSE SLA %"]]
    data_sla += [
        [oper_sla[0], sla_ops_req, sla_ops_sum, proc_ops],
        [oper_sla[1], sla_add_req, sla_add_sum, round(sla_add_sum / (sla_sum + 1e-5), 3)],
        [oper_sla[2], 0, 0, round(0 / (sla_sum + 1e-5), 4)],
        [oper_sla[3], sla_orch_req, sla_orch_sum, round(sla_orch_sum / (sla_sum + 1e-5), 3)],
        ['Total', (sla_ops_req + sla_add_req + sla_orch_req), (sla_ops_sum + sla_add_sum + sla_orch_sum),
         str(round(all_sla_proc, 3))]
    ]

    rows_sla = [
        data_sla[0]
    ]
    for i in range(1, len(data_sla)):
        rows_sla += [data_sla[i]]

    print(table.pretty_table(rows_sla))

    data_sla_tr = [
        ["Deleted SLA:", round(deleted_sla / (sla_sum + 1e-5) * 100, 1),
         "%", "(", deleted_sla, "from", sla_sum, ")"],
        ["Deleted id=", *list_deleted_sla],
        ["Operators from False SLA"],
    ]
    data_sla_tr += data_sla_detail
    return rows_am, rows_m, rows_t, data_sla, data_sla_tr


def save_final_data(file_nm, _type, rows_am, rows_m, rows_t, data_sla, data_sla_tr):
    print("Filename is", file_nm)
    with open(path + file_nm, 'w') as file:
        all_functions.print_to_file(rows_am, file)
        all_functions.print_to_file(rows_m, file)
        all_functions.print_to_file(rows_t, file)
        all_functions.print_to_file(data_sla, file)
    if _type == 'transfers':
        # запись сла в файл
        with open(path_sla + "sla_" + file_nm, 'w') as file:
            all_functions.print_to_file(data_sla_tr, file)
    return 1


def main(date, date_start, date_stop, month_dt, filename, filename_stv):
    conn = connection.cred(settings.db_local_vm)

    print("Get data from DB")
    dict_am_auto, dict_am_manual, dict_am_cancel, dict_am_error, \
        dict_m_suc, dict_m_bot, dict_m_cancel, dict_m_error = formulas_tr.zapolni_list_id_tr(conn, date)
    print("Analytics types and points")

    type_a = ["-a", 'auto']
    type_am = ["-am", 'auto-manual']
    type_m = ["-m", 'manual']

    d_a = id_to_data_tr(conn, dict_am_auto, oper_am, type_a, '')
    d_am = id_to_data_tr(conn, dict_am_manual, oper_am, type_am, '')
    d_am_notdone = id_to_data_tr(conn, dict_am_cancel, oper_am, type_am, 'Cancel')
    d_am_notdone += id_to_data_tr(conn, dict_am_error, oper_am, type_am, 'Error')

    d_m = id_to_data_tr(conn, dict_m_suc, oper_all, type_m, '')
    d_m_bot = id_to_data_tr(conn, dict_m_bot, ["'mmops'"], type_a, '')
    d_m_notdone = id_to_data_tr(conn, dict_m_cancel, oper_all, type_m, 'Cancel')
    d_m_notdone += id_to_data_tr(conn, dict_m_error, oper_all, type_m, 'Error')

    data_raw = d_a + d_am + d_am_notdone + d_m + d_m_bot + d_m_notdone

    dataframe = pd.DataFrame(data_raw, columns=["id", "operation", "operation_name", "section",
                                                'done_not_done', 'not_done_type',
                                                "number_done", "point",
                                                "date_requested", "link", "chat_name", "requester_name"
                                                ])

    print('Start evaluating sla')
    from ReportTransf import sla_tr
    dict_am_sla, dict_m_sla, deleted_sla, \
        list_sla_reason, list_deleted_sla, list_false_sla, data_sla_detail = sla_tr.final_result(conn, dict_am_manual,
                                                                                                 dict_am_cancel,
                                                                                                 dict_am_error,
                                                                                                 dict_m_suc,
                                                                                                 dict_m_cancel,
                                                                                                 dict_m_error)

    # Создание файла с детализацией отчета (ETL)
    df_sla = pd.DataFrame(data_sla_detail[1:], columns=data_sla_detail[0])
    df_final = dataframe.merge(df_sla, how='left', on='id', suffixes=(None, 'sla_'))

    df_final['month_dt'] = month_dt
    df_final['report_name'] = 'transfers'
    df_final['customer'] = 'tc'
    df_final['date_requested'] = df_final['date_requested'] + pd.Timedelta(hours=3)

    # запись ETL в файл
    df_final.to_csv(path_etl + "etl_" + filename.replace('.txt', '.csv'),
                    columns=settings.etl_final_columns,
                    index=False)

    conn.close()

    # Сборка данных для отчета
    calculate_all(
        date_start, date_stop,
        dataframe,
        df_final,
        filename,
        'transfers',
        deleted_sla, list_deleted_sla, data_sla_detail)
    calculate_all(
        date_start, date_stop,
        dataframe[dataframe['chat_name'].isin(operations_tr.chat_name_stv)],
        df_final[df_final['chat_name'].isin(operations_tr.chat_name_stv)],
        filename_stv,
        'transfers_stv',
        deleted_sla, list_deleted_sla, data_sla_detail)
    return 1


def calculate_all(date_start, date_stop, df_tr, df_sla, file_nm, transfers_type,
                  deleted_sla, list_deleted_sla, data_sla_detail):
    # Расчет всех данных по реквестам
    (am_req, am_oper, am_a, am_m, am_c, am_e, am_p, am_p_d,
     m_req, m_oper, m_m, m_b, m_c, m_e, m_p, m_p_d,
     g_req, g_oper, g_suc, g_suc_sla, g_0, g_p, g_p_d, g_sla, g_sla_proc) = (
        calculate_requests_data(date_start, date_stop, df_tr, transfers_type))
    # Расчет данных по SLA
    (sla_ops_req, sla_ops_sum, sla_add_req, sla_add_sum, sla_orch_req, sla_orch_sum,
     sla_sum, all_sla_proc, str_sla,
     am_sla, m_sla, mmo_sla, cus_sla, all_sla, proc_ops) = calculate_sla_data(df_sla, g_sla, g_suc_sla, g_sla_proc)
    # Расчет данных в формате для сохранения в файл
    rows_am, rows_m, rows_t, data_sla, data_sla_tr = calculate_final_data(
        df_sla,
        am_req, am_oper, am_a, am_m, am_c, am_e, am_p, am_p_d,
        m_req, m_oper, m_m, m_b, m_c, m_e, m_p, m_p_d,
        g_req, g_oper, g_suc, g_0, g_p, g_p_d, g_sla, g_sla_proc,
        sla_ops_req, sla_ops_sum, sla_add_req, sla_add_sum, sla_orch_req, sla_orch_sum,
        sla_sum, all_sla_proc, str_sla,
        am_sla, m_sla, mmo_sla, cus_sla, all_sla, proc_ops,
        deleted_sla, list_deleted_sla, data_sla_detail
    )
    # Сохранение в файл
    save_final_data(file_nm, transfers_type, rows_am, rows_m, rows_t, data_sla, data_sla_tr)
    return 1


# main(settings.date)
