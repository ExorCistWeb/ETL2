import numpy as np


def print_to_file(data, file_name):
    for ind in range(0, len(data)):
        print(*data[ind], file=file_name, sep=",")
    print(" ", file=file_name, sep=",")
    return 1


def all_statuses(item, cursor):
    query = ''' SELECT status, date_requested, "user" FROM public."HistoryStatus"
        WHERE (request_id = {}) AND (deleted = 'false') 
        ORDER BY date_requested ASC'''.format(item)
    cursor.execute(query)
    res_string = cursor.fetchall()
    if not res_string:
        return []
    else:
        return res_string


def string_status_time(list_statuses):
    if list_statuses:
        res = ''.join(str(item[0])+' - ' + item[1].strftime("%Y-%m-%d %H:%M:%S") + '; ' for item in list_statuses)
    else:
        res = ''
    return res


def vivedi_ssilku(item, cursor):
    link_qur = ''' SELECT "link" FROM public."RequestSlack"
    LEFT JOIN public."Request"
        ON public."RequestSlack".request_id = public."Request".id
    WHERE (public."RequestSlack".id = {}) '''.format(item)
    cursor.execute(link_qur)
    link = cursor.fetchall()[0][0]
    return link


def req_id_by_link(link, cursor):
    link_qur = '''
    SELECT request_id FROM public."RequestSlack"
    WHERE (public."RequestSlack"."link" = '{}')
    '''.format(link)
    cursor.execute(link_qur)
    request_id = cursor.fetchall()
    if not request_id:
        return []
    return [item[0] for item in request_id]


def time_list_new(list_statuses, if_hold, if_unhold):
    text_list = [item[0] for item in list_statuses]
    time_list = []
    for i in range(0, len(text_list)):
        if text_list[i] in if_hold or text_list[i] in if_unhold:
            time_list.append(list_statuses[i])
    return time_list


def duration_between_statuses(t_list, if_hold, if_unhold):
    # расчет времени между статусами в порядке от первого к последнему
    time_list = time_list_new(t_list, if_hold, if_unhold)
    n = len(time_list)
    duration = 0
    if n == 0:
        duration = 0
    elif n == 1 and time_list[0][0] in if_hold:
        duration = 0
    elif (n % 2 == 0 and time_list[n - 1][0] in if_unhold):
        for i in np.arange(0, n, 2):
            duration += int((time_list[n - i - 1][1] - time_list[n - i - 2][1]).total_seconds())
    elif (n % 2 == 1 and time_list[n - 1][0] in if_hold):
        for i in np.arange(0, n - 1, 2):
            duration += int((time_list[n - i - 2][1] - time_list[n - i - 3][1]).total_seconds())
    else:
        i = 0
        while i < n:
            # print(i, time_list[i][0])
            if (i + 2) == n:
                if time_list[i][0] in if_hold and time_list[i + 1][0] in if_unhold:
                    # print("case 1 end")
                    duration += int((time_list[i + 1][1] - time_list[i][1]).total_seconds())
                    break
                elif time_list[i][0] in if_hold and time_list[i + 1][0] in if_hold:
                    duration += 0
                    break
                else:
                    duration += 0
                    break
            elif time_list[i][0] in if_hold and (i + 1 == n):
                # print("case 00")
                duration += 0
                break
            elif time_list[i][0] in if_unhold and (i + 1 == n):
                # print("case 01")
                duration += 0
                break
            elif time_list[i][0] in if_hold and time_list[i + 1][0] in if_unhold and time_list[i + 2][0] in if_hold:
                # print("case 1")
                duration += int((time_list[i + 1][1] - time_list[i][1]).total_seconds())
                i += 2
            elif time_list[i][0] in if_hold and time_list[i + 1][0] in if_hold and time_list[i + 2][0] in if_unhold:
                # print("case 2")
                duration += int((time_list[i + 2][1] - time_list[i][1]).total_seconds())
                i += 3
            elif time_list[i][0] in if_hold and time_list[i + 1][0] in if_unhold and time_list[i + 2][0] in if_unhold:
                # print("case 3")
                duration += int((time_list[i + 2][1] - time_list[i][1]).total_seconds())
                i += 3
            elif time_list[i][0] in if_unhold and time_list[i + 1][0] in if_hold and i + 1 != n:
                # print("case 4")
                duration += 0
                i += 1
            else:
                duration = 0
                break
        print(duration)
    return duration
