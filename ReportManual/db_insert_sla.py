import pandas as pd
import numpy as np
import sys
import connection
import settings

conn = connection.cred(settings.db_local_vm)
cursor = conn.cursor()

transf_filename = settings.settings_from_data(settings.date_start, settings.date_stop)['transf_filename']
acc_filename = settings.settings_from_data(settings.date_start, settings.date_stop)['acc_filename']

filename_transf = settings.path_transf_sla + "sla_" + transf_filename
filename_acc = settings.path_acc_sla + "sla_" + acc_filename

with open(filename_transf, 'r') as file1,\
        open(filename_acc, 'r') as file2:
    data_tr = pd.read_csv(file1, skiprows=3)
    data_acc = pd.read_csv(file2, skiprows=2)

print(data_tr)
print(data_acc)

transfers = data_tr[['id', 'Taken', 'Done', 'is_exc', 'real_time']].copy()
accounts = data_acc[['id', 'Taken', 'Done', 'is_exc', 'real_time']].copy()


def create_rows_to_insert(rows_list):
    template = "({}, '{}'::varchar(50), '{}'::varchar(50), '{}'::boolean, '{}'::numeric(25,1)),"
    res_str = ''
    for row in rows_list:
        is_false_sla = True if row[3] == 'y' else False
        res_str += template.format(row[0], row[1], row[2], is_false_sla, row[4])
    return res_str[:-1]


def update_date_req(values_list):
    query_update = '''
    INSERT INTO public."HistorySLA" (request_id, op_taken, op_done, is_false_sla, sla_time) 
    VALUES {};
    '''.format(values_list)
    cursor.execute(query_update)
    conn.commit()
    return 1


def check_id():
    query_distinct_id = '''
        SELECT DISTINCT request_id FROM public."HistorySLA"
        '''
    cursor.execute(query_distinct_id)
    res = cursor.fetchall()
    id_list = np.empty(0, int)
    for i in range(len(res)):
        id_list = np.append(id_list, int(res[i][0]))
    return id_list


def insert_db(check_list, dataset, text):
    print('\n' + text)
    if not check_list:
        print('Нет совпадений по бд и по датасетам')
        values_str = create_rows_to_insert(dataset.values.tolist())
        update_date_req(values_str)
        print('Успешный INSERT {} в базу'.format(text))
    else:
        print('ты хочешь вставить {} штук с совпадением {}'.format(len(check_list), text))
        print(check_list)
        list_additional = list(set(list(dataset['id'])) - set(db_sla_list))
        print('Следующих {} штук нет в БД, их нужно заинсертить'.format(len(list_additional)))
        print(list_additional)
        data_additional = dataset[dataset['id'].isin(list_additional)]
        if list_additional:
            print('Вставляю недостающие реквесты')
            print('Проверь и введи "y": ')
            yes_str = input()
            if yes_str == 'y':
                values_str1 = create_rows_to_insert(data_additional.values.tolist())
                update_date_req(values_str1)
                print('Успешный INSERT {} в базу'.format(text))
            else:
                print('Введено не y, ничего не отправлено')
    return 1


db_sla_list = check_id()
transfers_check = list(set(db_sla_list) & set(list(transfers['id'])))
accounts_check = list(set(db_sla_list) & set(list(accounts['id'])))

print('\nВведи y, чтобы продолжить')
yes_str = input()
if yes_str != 'y':
     sys.exit()

insert_db(transfers_check, transfers, 'transfers')
insert_db(accounts_check, accounts, 'accounts')
