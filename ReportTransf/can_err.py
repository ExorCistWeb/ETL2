import numpy as np
import pandas as pd
import connection
import settings
from ReportTransf import query_tr, operations_tr

path = settings.path_canerr
op_am = operations_tr.oper_auto_manual
op_m = op_am + operations_tr.oper_custom_mmops


def vichesli_oshibki(cursor, date, operation, query, chat_filter, case):
    cursor.execute(query(operation, date, chat_filter))
    pre_list = cursor.fetchall()
    id_list = np.empty(0, int)
    for i in range(len(pre_list)):
        id_list = np.append(id_list, int(pre_list[i][0]))

    reason_list_can = np.empty(0, int)
    reason_list_err = np.empty(0, int)
    for item in id_list:
        cursor.execute(query_tr.last_reason(item))
        reason_1 = cursor.fetchall()
        if reason_1:
            reason = reason_1[0][0]
            if reason == "Additional requests":
                cursor.execute(query_tr.pre_last_reason(item))
                reason_2 = cursor.fetchall()
                if reason_2:
                    reason = reason_2[0][0].replace("'", "")
                else:
                    reason = ''
        else:
            reason = ''
        # cancel
        if (reason in ['Transfers disabled', 'Transfers forbidden', 'Duplicate', 'Fee error',
                       'Canceled by customer', 'Done by customer']):
            reason_list_can = np.append(reason_list_can, reason.replace("'", ""))
        # errors
        elif reason in ['Insufficient funds', 'Failed', 'No wl', 'Other reason']:
            reason_list_err = np.append(reason_list_err, reason.replace("'", ""))

    switch = {1: reason_list_can,
              2: reason_list_err}
    reason_list = switch[case]
    unique, counts = np.unique(reason_list, return_counts=True)
    reason_d = dict(zip(unique, counts))
    # print(am_mod1_reason)
    # dictionary[operation] = am_mod1_reason
    # print(dictionary[operation].keys())
    return reason_d


def print_table_oshibok(dictionary1, dictionary2, oper, name1, name2, index, file):
    list1 = np.empty(0, int)
    for i in range(0, len(oper)):
        for j in range(0, len(dictionary1[oper[i]])):
            string = name1 + " " + "(" + oper[i].replace("\'", "") + ")"
            list1 = np.append(list1, string)

    for i in range(0, len(oper)):
        for j in range(0, len(dictionary2[oper[i]])):
            string = name2 + " " + "(" + oper[i].replace("\'", "") + ")"
            list1 = np.append(list1, string)
    a1 = [list(dictionary1[oper[i]].keys())[j] for i in range(0, len(oper)) for j in
          range(0, len(dictionary1[oper[i]]))]
    a2 = [list(dictionary2[oper[i]].keys())[j] for i in range(0, len(oper)) for j in
          range(0, len(dictionary2[oper[i]]))]
    a3 = np.append(a1, a2)
    arrays = [[i for i in range(index, len(list1) + index)], list1, [1] * len(list1), a3]
    # [1]*len(list1) - нумерация ошибок по операции, по умолчанию ставится 1
    # print(arrays)
    data1 = np.empty(0, int)

    for item in oper:
        for i in dictionary1[item].keys():
            data1 = np.append(data1, dictionary1[item][i])

    for item in oper:
        for i in dictionary2[item].keys():
            data1 = np.append(data1, dictionary2[item][i])
    df = pd.DataFrame(data1, index=arrays)
    # for row in df.iterrows():
    #    print(row[1][0])
    print(df.to_csv(index=True, header=False))
    if df.empty:
        return 0
    else:
        # print(name, file=file)
        print(df.to_csv(index=True, header=False, line_terminator='\n\n'), file=file)
        print(" ", file=file)
        return 1


def main(date, tr_type, file_nm):
    conn = connection.cred(settings.db_local_vm)
    cursor = conn.cursor()

    dict_am_cancel = dict.fromkeys(op_am)
    dict_am_error = dict.fromkeys(op_am)
    dict_m_cancel = dict.fromkeys(op_m)
    dict_m_error = dict.fromkeys(op_m)

    for oper in op_am:
        dict_am_cancel[oper] = vichesli_oshibki(cursor, date, oper, query_tr.id_query_am_cancel, tr_type, 1)
        dict_am_error[oper] = vichesli_oshibki(cursor, date, oper, query_tr.id_query_am_error, tr_type, 2)

    for oper in op_m:
        if oper != "'mmops'" and oper != "'custom'":
            dict_m_cancel[oper] = vichesli_oshibki(cursor, date, oper, query_tr.id_query_m_cancel, tr_type, 1)
            dict_m_error[oper] = vichesli_oshibki(cursor, date, oper, query_tr.id_query_m_error, tr_type, 2)
        else:
            dict_m_cancel[oper] = vichesli_oshibki(cursor, date, oper,
                                                   query_tr.id_query_cusmmo_not_done, tr_type, 1)
            dict_m_error[oper] = vichesli_oshibki(cursor, date, oper,
                                                  query_tr.id_query_cusmmo_not_done, tr_type, 2)

    conn.close()

    len_data1 = len([(k, v) for k, v in dict_am_cancel.items() if v]) + len(
        [(k, v) for k, v in dict_am_error.items() if v]) + 1

    print("Filename is", file_nm)
    with open(path + file_nm, 'w') as file:
        print("Auto-Manual\n", file=file)
        print_table_oshibok(dict_am_cancel, dict_am_error, op_am, "Cancel", "Error", 1, file)

        print("Manual\n", file=file)
        print_table_oshibok(dict_m_cancel, dict_m_error, op_m, "Cancel", "Error", len_data1, file)

    return 1



# main('all', filename)
# main('stv', filename_stv)
