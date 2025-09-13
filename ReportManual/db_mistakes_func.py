import numpy as np
import pandas as pd
from ReportMain import all_functions
import connection
import settings

conn = connection.cred(settings.db_local_vm)
cursor = conn.cursor()


def result_to_list(list1):
    id_list = np.empty(0, int)
    for i in range(len(list1)):
        id_list = np.append(id_list, int(list1[i][0]))
    if len(id_list) == 0:
        return []
    return sorted(list(id_list))


def check_last_status(id_list):
    res_list = np.empty(0, int)
    for item in id_list:
        status = last_status(item)
        if status == [] or status == 'Hold' or status == 'Unhold' or status == 'Approved':
            continue
        else:
            res_list = np.append(res_list, item)
    return list(res_list)


def done_without_number(dates):
    query = '''SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."HistoryStatus".request_id = public."Request".id
LEFT JOIN public."RequestSlack"
    ON public."RequestSlack".request_id = public."Request".id
WHERE (public."Request".date_requested BETWEEN {} AND {})
AND (status = 'Done') AND (deleted = 'false') AND ("user" LIKE '%Operator%') 
AND (number_of_operations_done is null) 
AND (chat_name != 'alena-test')
AND (operation != 'Onchain confirmation')
AND (operation != 'Offchain confirmation') 
AND (operation != 'Convert-to-USDT20 confirmation')
AND (operation != 'Alarm') '''.format(dates[0], dates[1])
    cursor.execute(query)
    pre_list = cursor.fetchall()
    id_list = result_to_list(pre_list)
    return id_list


def last_status(req_id):
    qur_status = '''SELECT status FROM public."HistoryStatus"
   WHERE (request_id = {}) Order by date_requested DESC LIMIT 1'''.format(req_id)
    cursor.execute(qur_status)
    res = cursor.fetchall()
    if not res:
        status = []
    else:
        status = res[0][0]
    return status


def no_done(dates):
    query = '''
SELECT 
    DISTINCT r."id" 
FROM public."Request" r
LEFT JOIN public."HistoryStatus" hs
    ON hs.request_id = r.id
LEFT JOIN public."RequestSlack" rs
    ON rs.request_id = r.id
WHERE r.date_requested BETWEEN {} AND {}
AND (hs.status = 'Taken') AND (hs.deleted = 'false') AND (hs."user" LIKE '%Operator%' or hs."user" LIKE '%MMOPS%')
AND r.operation NOT IN ('Onchain confirmation', 'Offchain confirmation', 'Convert-to-USDT20 confirmation', 
'Manager task')
AND r.operation is not null
AND rs.chat_name != 'alena-test'

EXCEPT

SELECT r."id" 
FROM public."Request" r
LEFT JOIN public."HistoryStatus" hs
    ON r.id = hs.request_id 
WHERE hs.status IN ('Done', 'Not done', 'Skip')
AND (hs.deleted = false) AND (r.date_requested BETWEEN {} AND {})
'''.format(dates[0], dates[1],
           dates[0], dates[1])
    cursor.execute(query)
    pre_list = cursor.fetchall()
    id_list = result_to_list(pre_list)
    result_list = check_last_status(id_list)
    return result_list


def no_taken(dates):
    query = '''SELECT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."HistoryStatus".request_id = public."Request".id
WHERE (public."Request".date_requested BETWEEN {} AND {})
AND (status = 'Done') AND (deleted = 'false') AND ("user" LIKE '%Operator%' or "user" LIKE '%MMOPS%')
AND (operation != 'Onchain confirmation')
AND (operation != 'Offchain confirmation') 
AND (operation != 'Convert-to-USDT20 confirmation')
AND (operation != 'Fees volumes report')
AND (operation != 'Alarm')
EXCEPT
SELECT request_id FROM public."HistoryStatus"
WHERE (public."HistoryStatus".date_requested BETWEEN {} AND {})
AND (status = 'Not done') AND (deleted = 'false')
EXCEPT
SELECT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."HistoryStatus".request_id = public."Request".id
WHERE (public."Request".date_requested BETWEEN {} AND {})
AND (status = 'Taken') AND (deleted = 'false')
EXCEPT
SELECT public."Request".id FROM public."Request"
LEFT JOIN public."RequestSlack"
    ON public."RequestSlack".request_id = public."Request".id
WHERE (chat_name = 'alena-test') AND (public."Request".date_requested BETWEEN {} AND {})'''.format(dates[0], dates[1],
                                                                                                   dates[0], dates[1],
                                                                                                   dates[0], dates[1],
                                                                                                   dates[0], dates[1])
    cursor.execute(query)
    pre_list = cursor.fetchall()
    id_list = result_to_list(pre_list)
    return id_list


def no_taken_white_check(dates):
    query = '''SELECT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."HistoryStatus".request_id = public."Request".id
WHERE (public."Request".date_requested BETWEEN {} AND {})
AND (status = 'White check') AND (deleted = 'false') AND ("user" LIKE '%Operator%')
AND (operation != 'Onchain confirmation')
AND (operation != 'Offchain confirmation') 
AND (operation != 'Convert-to-USDT20 confirmation')
AND (operation != 'Fees volumes report')
AND (operation != 'Alarm')
EXCEPT
SELECT request_id FROM public."HistoryStatus"
WHERE (public."HistoryStatus".date_requested BETWEEN {} AND {})
AND (status = 'Not done') AND (deleted = 'false')
EXCEPT
SELECT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."HistoryStatus".request_id = public."Request".id
WHERE (public."Request".date_requested BETWEEN {} AND {})
AND (status = 'Taken') AND (deleted = 'false')
EXCEPT
SELECT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."HistoryStatus".request_id = public."Request".id
WHERE (public."Request".date_requested BETWEEN {} AND {})
AND (status = 'Done') AND (deleted = 'false')
EXCEPT
SELECT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."HistoryStatus".request_id = public."Request".id
WHERE (public."Request".date_requested BETWEEN {} AND {})
AND (status = 'Skip') AND (deleted = 'false')
EXCEPT
SELECT public."Request".id FROM public."Request"
LEFT JOIN public."RequestSlack"
    ON public."RequestSlack".request_id = public."Request".id
WHERE (chat_name = 'alena-test' or chat_name = 'auto-transfers-cfs') 
AND (public."Request".date_requested BETWEEN {} AND {})'''.format(
        dates[0], dates[1],
        dates[0], dates[1],
        dates[0], dates[1],
        dates[0], dates[1],
        dates[0], dates[1],
        dates[0], dates[1])
    cursor.execute(query)
    pre_list = cursor.fetchall()
    id_list = result_to_list(pre_list)
    return id_list


def no_done0_reason(dates):
    query = '''
    SELECT 
        r.id 
    FROM public."Request" AS r
    LEFT JOIN public."HistoryStatus" hs 
        ON hs.request_id = r.id
    LEFT JOIN public."HistoryReason" hr 
        ON hr.request_id = r.id
        AND hr.reason NOT IN ('Service_id_1', 'Service_id_3', 'Service_id_2', 'Additional requests',
        'Orchestrator Not Found', 'Orchestrator Not Found (Account)', 'Orchestrator Not Found (Asset)',
        'Orchestrator Not Found (Wallet)')
    LEFT JOIN public."RequestSlack" rs 
        ON rs.request_id = r.id
    WHERE (r.date_requested BETWEEN {} AND {})
      AND (hs.status = 'Not done') 
      AND (hs.deleted = 'false') 
      AND (hs."user" LIKE '%Operator%' OR hs."user" LIKE '%MMOPS%')
      AND (r.operation NOT IN ('Alarm', 'Onchain confirmation', 'Offchain confirmation', 
      'Convert-to-USDT20 confirmation', 'Manager task'))
      AND (r.operation NOT LIKE '%G%') AND (r.operation NOT LIKE '%Y%') AND (r.operation NOT LIKE '%R%') 
      AND (rs.chat_name != 'alena-test') 
      AND (hr.reason IS NULL )

    EXCEPT
    
    SELECT r.id 
    FROM public."Request" AS r 
    LEFT JOIN public."HistoryStatus" AS hs ON r.id = hs.request_id 
    WHERE (hs.status = 'Done' OR hs.status = 'Skip') 
      AND (hs.deleted = false) 
      AND (r.date_requested BETWEEN {} AND {})
'''.format(dates[0], dates[1],
           dates[0], dates[1])
    cursor.execute(query)
    pre_list = cursor.fetchall()
    id_list = result_to_list(pre_list)
    return id_list


def combo_done_not_done(dates):
    # беру все Not done реквесты за нужные даты
    query_not_done = '''
    SELECT 
        DISTINCT hs.request_id 
    FROM public."Request" r
    LEFT JOIN public."HistoryStatus" hs
        ON r.id = hs.request_id 
    WHERE (status = 'Not done') 
    AND (hs.deleted = false)
    AND (r.date_requested BETWEEN {} AND {})'''.format(dates[0], dates[1])
    cursor.execute(query_not_done)
    pre_list = cursor.fetchall()
    not_done_list = result_to_list(pre_list)
    # второй запрос на Done без фильтра на даты
    query_done = '''
    SELECT 
        DISTINCT hs.request_id 
    FROM public."HistoryStatus" hs
    WHERE (hs.request_id IN ({}))
    AND (hs.status = 'Done') AND (hs.deleted = false)
    '''.format(str(not_done_list)[1:-1])
    cursor.execute(query_done)
    final_list = cursor.fetchall()
    id_list = result_to_list(final_list)
    return id_list


def not_done_without_0(dates):
    query = '''SELECT DISTINCT public."HistoryStatus".request_id FROM public."Request" 
    LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
    WHERE (status = 'Not done') AND (public."HistoryStatus".deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})
    AND (public."Request".number_of_operations_done is null)
    AND (operation NOT LIKE '%confirmation%')
    AND (operation != 'Alarm')
    EXCEPT
    SELECT public."Request".id FROM public."Request" 
    LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
    WHERE (status = 'Skip') AND (public."HistoryStatus".deleted = false) 
    AND (public."Request".date_requested BETWEEN {} AND {})'''.format(dates[0], dates[1], dates[0], dates[1])
    cursor.execute(query)
    pre_list = cursor.fetchall()
    id_list = result_to_list(pre_list)
    return id_list


def stv_manual_to_delete(dates):
    query = '''
    SELECT 
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON r."id" = rs.request_id
    LEFT JOIN public."HistoryStatus" hs
        ON r."id" = hs.request_id
    WHERE hs.status = 'Manual' AND hs.deleted = false
    AND rs.chat_name IN ('stv-auto-transfers', 'stv-external-transfers')
    AND r.date_requested BETWEEN {} AND {}
    '''.format(dates[0], dates[1])
    cursor.execute(query)
    pre_list = cursor.fetchall()
    id_list = result_to_list(pre_list)
    return id_list


def done_next_month(dates):
    query = '''SELECT DISTINCT request_id 
    FROM public."Request" 
    LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
    WHERE 1=1
    AND status in ('Done', 'Not done')
    AND (public."HistoryStatus".deleted = false)
    AND (public."Request".date_requested >= '{}') AND (public."Request".date_requested < {})
    AND (public."HistoryStatus".date_requested BETWEEN {} AND {})
    ORDER by 1 desc'''.format(settings.date_check_req, dates[0], dates[0], dates[1])
    cursor.execute(query)
    pre_list = cursor.fetchall()
    id_list = result_to_list(pre_list)
    return id_list


def print_results(table, text):
    print(text)
    for i in range(0, len(table)):
        print(table[i][0], table[i][1], table[i][2], table[i][3])
    print("")
    return 1


def dataframe_query(case, item):
    query0 = '''SELECT public."Request".id, "user", operation, link
                FROM public."Request"
                LEFT JOIN public."HistoryStatus"
                    ON public."HistoryStatus".request_id = public."Request".id
                LEFT JOIN public."RequestSlack"
                    ON public."RequestSlack".request_id = public."Request".id
                WHERE (public."Request".id = {})
                ORDER BY public."HistoryStatus".date_requested DESC LIMIT 1'''.format(item)
    query1 = '''SELECT public."Request".id, public."Request".operation, public."Request".date_requested, 
            public."HistoryStatus".date_requested, link 
            FROM public."Request"
            LEFT JOIN public."HistoryStatus"
                ON public."HistoryStatus".request_id = public."Request".id
            LEFT JOIN public."RequestSlack"
                ON public."RequestSlack".request_id = public."Request".id
            WHERE (public."Request".id = {})
            ORDER BY public."HistoryStatus".date_requested DESC LIMIT 1'''.format(item)
    query = query0 if case == 0 else query1
    return query


def create_dataframe(list_id, case=0):
    data = []
    for item in list_id:
        query = dataframe_query(case, item)
        cursor.execute(query)
        string = cursor.fetchall()
        if case == 0:
            row = [[list_id.index(item) + 1, string[0][0], string[0][1], string[0][2], string[0][3]]]
        else:
            row = [[list_id.index(item) + 1, string[0][0], string[0][1], string[0][2], string[0][3], string[0][4]]]
        data += row
    col0 = ['no', 'req_id', 'user', 'oper', 'link']
    col1 = ['no', 'req_id', 'operation', 'date_req', 'date_done', 'link']
    col = col0 if case == 0 else col1
    df = pd.DataFrame(data, columns=col)
    if df.empty:
        print("No errors")
        print("")
        return df
    else:
        print(df.to_string())
        print("")
        return df


def update_prev_statuses(request_id, change_status):
    query_update = '''
    UPDATE public."HistoryStatus"
    SET deleted = true
    WHERE request_id = {} and status = '{}'
    '''.format(request_id, change_status)
    cursor.execute(query_update)
    conn.commit()
    return 1


def update_done0(request_id):
    query_update = '''
    UPDATE public."Request"
    SET number_of_operations_done = 0
    WHERE "id" = {}
    '''.format(request_id)
    cursor.execute(query_update)
    conn.commit()
    return 1


def insert_reason(request_id, reason, change_date):
    query_update = '''
    INSERT INTO public."HistoryReason" (request_id, reason, "user", date_requested) VALUES
    ({}, '{}', 'Operator 99', {});
    '''.format(request_id, reason, change_date)
    cursor.execute(query_update)
    conn.commit()
    return 1


def update_white_check_user(request_id_list):
    query_update = f'''
    UPDATE public."HistoryStatus"
    SET "user" = 'janus_bot'
    WHERE status = 'White check'
    and request_id = ANY(%s)
    '''
    cursor.execute(
        query=query_update,
        vars=(request_id_list,)
    )
    conn.commit()
    return 1


def list_last_status(list_statuses):
    text_list = [item[0] for item in list_statuses]
    list_done = []
    list_not_done = []
    for i in range(0, len(text_list)):
        if text_list[i] == 'Done':
            list_done.append(i)
        elif text_list[i] == 'Not done':
            list_not_done.append(i)
    max_done = max(list_done) if list_done else 0
    max_not_done = max(list_not_done) if list_not_done else 0
    max_status = max_done if max_done > max_not_done else max_not_done
    l_status = list_statuses[max_status][0]
    l_operator = list_statuses[max_status][2]
    return l_status, l_operator


def edit_done_with_no_done(data_req):
    print('Проверь реквесты Combo Done with Not done status и введи "y", чтобы их все исправить')
    print('Введи "y": ')
    yes_str = input()
    if yes_str == 'y':
        list_req = list(data_req['req_id'])
        for request_id in list_req:
            all_statuses = all_functions.all_statuses(request_id, cursor)
            l_status, l_operator = list_last_status(all_statuses)
            if l_operator in ['MMOPS_request_bot', 'bsg_transfers_BO', 'janus_bot']:
                print('Check request_id {} because operator == {}'.format(request_id, l_operator))
            elif l_status == 'Done' or l_status == 'White check':
                update_prev_statuses(request_id, 'Not done')
                print('in request_id = {} deleted all Not done statuses'.format(request_id))
            elif l_status == 'Not done':
                update_prev_statuses(request_id, 'Done')
                print('in request_id = {} deleted all Done statuses'.format(request_id))
            else:
                print('Check request_id = {}'.format(request_id))
    else:
        print('Введено не y, ничего не исправлено')
    print('')
    return 1


def edit_not_done_without_0(data_req):
    print('Проверь реквесты Not done without 0 и введи "y", чтобы их все исправить')
    print('Введи "y": ')
    yes_str = input()
    if yes_str == 'y':
        list_req = list(data_req['req_id'])
        for request_id in list_req:
            all_statuses = all_functions.all_statuses(request_id, cursor)
            l_status, l_operator = list_last_status(all_statuses)
            if l_status == 'Not done':
                update_done0(request_id)
                print('in request_id = {} set done = 0'.format(request_id))
            else:
                print('Check request_id = {}'.format(request_id))
    else:
        print('Введено не y, ничего не исправлено')
    print('')
    return 1


def update_date_req(request_id, change_date):
    query_update = '''
    UPDATE public."Request"
    SET date_requested = {}
    WHERE "id" = {}
    '''.format(change_date, request_id)
    cursor.execute(query_update)
    conn.commit()
    return 1


def edit_date_requested(data_req, date):
    print('Проверь реквесты Done in this month, but requested in PREVIOUS и введи "y", чтобы их все исправить')
    print('Введи "y": ')
    yes_str = input()
    if yes_str == 'y':
        list_req = data_req.values.tolist()
        for row in list_req:
            request_id = row[1]
            date_requested = row[3]
            update_date_req(request_id, date[0])
            print('in request_id = {} date_request edit from {} to {}'.format(request_id, date_requested, date[0]))
    else:
        print('Введено не y, ничего не исправлено')
    print('')
    return 1


def delete_manual_from_stv(request_id_list):
    query_update = f'''
    DELETE FROM public."HistoryStatus"
    WHERE status = 'Manual'
    and request_id = ANY(%s)     
    '''
    cursor.execute(
        query=query_update,
        vars=(request_id_list,)
    )
    conn.commit()
    return 1


def edit_stv_manual(data_req):
    print('Проверь реквесты STV Manual transfers и введи "y", чтобы удалить все Manual')
    print('Введи "y": ')
    yes_str = input()
    if yes_str == 'y':
        list_req = list(data_req['req_id'])
        delete_manual_from_stv(list_req)
        print('in request_id = {} \n delete status = Manual'.format(list_req))
    else:
        print('Введено не y, ничего не исправлено\n')
    print('')
    return 1


def edit_no_done0_reason(data_req, date):
    print('Проверь реквесты No Done 0 reason и введи "y", чтобы их все исправить')
    print('Введи "y": ')
    yes_str = input()
    reason = 'Canceled by customer'
    if yes_str == 'y':
        list_req = list(data_req['req_id'])
        for request_id in list_req:
            insert_reason(request_id, reason, date[0])
            print('in request_id = {} insert reason = {} '.format(request_id, reason, date[0]))
    else:
        print('Введено не y, ничего не исправлено')
    print('')
    return 1


def edit_data_white_check(data_req):
    print('Проверь реквесты No taken/done status, but white check \n'
          ' и введи "y", чтобы их всем поставить user = janus_bot для White Check')
    print('Введи "y": ')
    yes_str = input()
    if yes_str == 'y':
        list_req = list(data_req['req_id'])
        update_white_check_user(list_req)
        print('in request_id = {} \n set user = bsq_transfers_bot'.format(list_req))
    else:
        print('Введено не y, ничего не исправлено\n')
    print('')
    return 1
