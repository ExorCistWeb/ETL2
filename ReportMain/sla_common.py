import numpy as np
import pandas as pd

col_names_for_sla_oper = [['id', 'type', 'tc_or_bq',
                           'Date', 'Operation', 'num_oper', 'Link', 'Taken', 'Done',
                           'Reason', 'real_time', 'sla_time', 'is_exc'
                           ]]


def dr_query(oper, cursor):
    # функция выполнения запросов Done-Requested
    d_t = ''' SELECT EXTRACT(EPOCH FROM (
   (SELECT date_requested FROM public."HistoryStatus" WHERE deleted=false AND (request_id={}) AND (status='Done') AND (deleted = 'false') ORDER BY date_requested DESC LIMIT 1) -
   (SELECT date_requested FROM public."HistoryStatus" WHERE deleted=false AND (request_id={}) AND (status='Requested') AND (deleted = 'false') ORDER BY date_requested DESC LIMIT 1)
       )) '''.format(oper, oper)
    cursor.execute(d_t)
    time = cursor.fetchall()[0][0]
    return time


# функция выполнения запросов Done-Taken
def dt_query(oper, cursor):
    d_t = ''' SELECT EXTRACT(EPOCH FROM (
   (SELECT date_requested FROM public."HistoryStatus" WHERE deleted=false AND (request_id={}) 
   AND (status='Done') AND ("user" ilike '%operator%') AND (deleted = 'false')
   ORDER BY date_requested DESC LIMIT 1) -
   (SELECT date_requested FROM public."HistoryStatus" WHERE deleted=false AND (request_id={}) 
   AND (status='Taken') AND ("user" ilike '%operator%') AND (deleted = 'false')
   ORDER BY date_requested DESC LIMIT 1)
       )) '''.format(oper, oper)
    cursor.execute(d_t)
    time = cursor.fetchall()[0][0]
    return time


def sla_data_from_db(id_all, cursor):
    query_distinct_id = '''
        SELECT DISTINCT request_id, operation, number_of_operations_done, op_taken, op_done, sla_time
        FROM public."HistorySLA"
        LEFT JOIN public."Request"
            ON public."Request".id = public."HistorySLA".request_id
        WHERE request_id in ({})
        '''.format(str(id_all)[1:-1])
    cursor.execute(query_distinct_id)
    res = cursor.fetchall()
    data = pd.DataFrame(res, columns=['request_id', 'operation', 'number_of_operations_done',
                                      'op_taken', 'op_done', 'sla_time'])
    dict_sla = {}
    dict_sla_all = {}
    for item in res:
        dict_sla[item[0]] = {
            'sla': float(item[5]),
            'sum_done': int(item[2]) if item[2] else 1
        }
        dict_sla_all[item[0]] = {
            'sla': float(item[5]),
            'op_taken': item[3],
            'op_done': item[4],
            'sum_done': int(item[2]) if item[2] else 1
        }
    return res, data, dict_sla, dict_sla_all


def num_oper_id(operation, cursor):
    query = ''' SELECT number_of_operations_done FROM public."Request"
    WHERE ("id" = {}) '''.format(operation)
    cursor.execute(query)
    number = cursor.fetchall()
    num = number[0][0]
    if (num is None) or (num == 0):
        num = 1
    return num


def operation_date_for_sla(item, cursor):
    date_qur = ''' SELECT operation, "date_requested" FROM public."Request" 
    WHERE ("id" = {})'''.format(item)
    cursor.execute(date_qur)
    result = cursor.fetchall()
    operation = result[0][0]
    date = result[0][1]
    if date is None:
        date = ''
    if operation is None:
        operation = ''
    return operation, date


def query_operator_fsla(item, status, cursor):
    case = {
        "'Taken'": '''SELECT "user" FROM public."HistoryStatus"
                      WHERE (request_id = {}) AND (status = 'Taken') AND (deleted = 'false')
                      ORDER BY date_requested ASC LIMIT 1'''.format(item),
        "'Done'": '''SELECT "user" FROM public."HistoryStatus"
                            WHERE (request_id = {}) AND (status in ('Done', 'Not done')) AND (deleted = 'false')
                            ORDER BY date_requested DESC LIMIT 1'''.format(item)
    }
    query = case[status]
    cursor.execute(query)
    res = cursor.fetchall()
    if res is None or not res:
        operator_name = "No ops name"
    else:
        operator_name = res[0][0]
    return operator_name


def link_for_sla(item, cursor):
    link_qur = ''' SELECT "link" FROM public."RequestSlack" 
   WHERE (request_id = {})'''.format(item)
    cursor.execute(link_qur)
    link = cursor.fetchall()[0][0]
    if link is None:
        link = 'no link2'
    return link


# функция расчета duration между всеми Unhold и Hold
def dur_query(oper, cursor):
    u_h = ''' SELECT DISTINCT status, public."HistoryStatus".date_requested FROM public."HistoryStatus"
LEFT JOIN public."Request"
    ON public."Request".id = public."HistoryStatus".request_id
WHERE (request_id = {}) AND (status='Hold' OR status='Blockchain' OR status='Unhold') AND (deleted = 'false')
ORDER BY public."HistoryStatus".date_requested ASC '''.format(oper)

    taken = ''' SELECT date_requested FROM public."HistoryStatus" 
      WHERE deleted=false AND (request_id={}) AND (status='Taken') 
      AND (deleted = 'false') ORDER BY date_requested DESC LIMIT 1 '''.format(oper)

    done = ''' SELECT date_requested FROM public."HistoryStatus" 
   WHERE deleted=false AND (request_id={}) AND (status='Done') 
   AND (deleted = 'false') ORDER BY date_requested DESC LIMIT 1 '''.format(oper)

    if_HOLD = ['Hold', 'Blockchain']

    cursor.execute(u_h)
    time_list = cursor.fetchall()

    n = len(time_list)
    duration = 0

    if n == 0:
        duration = 0
    elif (n == 1 and time_list[0][0] in if_HOLD):
        cursor.execute(done)
        time_done = cursor.fetchall()[0][0]
        duration = (time_done - time_list[0][1]).total_seconds()
    elif (n % 2 == 0 and time_list[n - 1][0] == "Unhold"):
        for i in np.arange(0, n, 2):
            duration += int((time_list[n - i - 1][1] - time_list[n - i - 2][1]).total_seconds())
    elif (n % 2 == 1 and time_list[n - 1][0] in if_HOLD):
        for i in np.arange(0, n - 1, 2):
            duration += int((time_list[n - i - 2][1] - time_list[n - i - 3][1]).total_seconds())
        cursor.execute(done)
        time_done = cursor.fetchall()[0][0]
        duration += (time_done - time_list[n - 1][1]).total_seconds()
    else:
        print("Double Hold/Unhold. req_id=", oper, "/ n=", n)
        print(time_list)
        i = 0
        while i < n:
            # print(i, time_list[i][0])
            if (i + 2) == n:
                if time_list[i][0] in if_HOLD and time_list[i + 1][0] == "Unhold":
                    # print("case 1 end")
                    duration += int((time_list[i + 1][1] - time_list[i][1]).total_seconds())
                    break
                elif time_list[i][0] in if_HOLD and time_list[i + 1][0] in if_HOLD:
                    cursor.execute(done)
                    time_done = cursor.fetchall()[0][0]
                    duration += (time_done - time_list[i][1]).total_seconds()
                    break
                else:
                    duration += 0
                    break
            elif time_list[i][0] in if_HOLD and (i + 1 == n):
                # print("case 00")
                cursor.execute(done)
                time_done = cursor.fetchall()[0][0]
                duration += (time_done - time_list[i][1]).total_seconds()
                break
            elif time_list[i][0] == "Unhold" and (i + 1 == n):
                # print("case 01")
                cursor.execute(done)
                time_done = cursor.fetchall()[0][0]
                duration += (time_done - time_list[i][1]).total_seconds()
                break
            elif time_list[i][0] in if_HOLD and time_list[i + 1][0] == "Unhold" and time_list[i + 2][0] in if_HOLD:
                # print("case 1")
                duration += int((time_list[i + 1][1] - time_list[i][1]).total_seconds())
                i += 2
            elif time_list[i][0] in if_HOLD and time_list[i + 1][0] in if_HOLD and time_list[i + 2][0] == "Unhold":
                # print("case 2")
                duration += int((time_list[i + 2][1] - time_list[i][1]).total_seconds())
                i += 3
            elif time_list[i][0] in if_HOLD and time_list[i + 1][0] == "Unhold" and time_list[i + 2][0] == "Unhold":
                # print("case 3")
                duration += int((time_list[i + 2][1] - time_list[i][1]).total_seconds())
                i += 3
            elif time_list[i][0] == "Unhold" and time_list[i + 1][0] in if_HOLD and i + 1 != n:
                # print("case 4")
                cursor.execute(taken)
                time_taken = cursor.fetchall()[0][0]
                duration += (time_list[i][1] - time_taken).total_seconds()
                i += 1
            else:
                duration = 0
                break
    return duration
