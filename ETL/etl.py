import pandas as pd
import os, sys
import connection
import settings
from ETL import etl_transfers_fee, etl_functions, etl_config

path_tr_etl = settings.path_transf_etl
path_acc_etl = settings.path_acc_etl
etl_path = settings.path_etl


def read_data(filename):
    data = pd.read_csv(filename, low_memory=False)
    data.columns = settings.etl_final_columns
    data['date_requested'] = pd.to_datetime(data['date_requested'])
    return data


def main(filename_tr, filename_acc, etl_filename, etl_la_filename):
    conn = connection.cred(settings.db_local_vm)
    cursor = conn.cursor()

    df_tr = read_data(path_tr_etl + "etl_" + filename_tr.replace('.txt', '.csv'))
    df_acc = read_data(path_acc_etl + "etl_" + filename_acc.replace('.txt', '.csv'))

    # Обработка текста во всех трансферах и сохранение в отдельный файл
    df_tr_label_amount = etl_transfers_fee.create_df_detailed(cursor, df_tr)
    file_tr_label_amount = etl_path + etl_la_filename.replace('.txt', '.csv')
    if os.path.exists(file_tr_label_amount):
        print('File {} already exist'.format(file_tr_label_amount))
    else:
        df_tr_label_amount.to_csv(file_tr_label_amount, index=False)

    df_etl = pd.concat([df_tr, df_acc])
    # Дополнение всех статусов одной строкой
    df_statuses = etl_functions.ids_statuses(list(df_etl['id']), cursor)
    df_etl_final_0 = pd.merge(df_etl, df_statuses, on='id', how='left')
    # Дополнение всех service_id одной строкой
    df_service_id = etl_functions.ids_service_id(list(df_etl['id']), cursor)
    df_etl_final = pd.merge(df_etl_final_0, df_service_id, on='id', how='left')
    # Сохранение в финальный файл
    file_etl_final = etl_path + etl_filename.replace('.txt', '.csv')
    if os.path.exists(file_etl_final):
        print('File {} already exist'.format(file_etl_final))
    else:
        df_etl_final.to_csv(file_etl_final,
                            columns=settings.etl_final_columns + ['statuses_string', 'service_id'],
                            index=False)

    # Запуск только после ручного ввода
    if not etl_functions.get_user_confirmation(f'Для инсерта в БД введите ReportAnalytics: '):
        sys.exit()

    # INSERT данных ReportAnalytics
    etl_functions.insert_into_table(
        df_etl_final.values.tolist(),
        etl_config.table_etl,
        settings.etl_final_columns + ['statuses_string', 'service_id']
    )

    # INSERT данных ReportAnalyticsTransfers
    etl_functions.insert_into_table(
        df_tr_label_amount.values.tolist(),
        etl_config.table_etl_transfers,
        df_tr_label_amount.columns
    )
    return len(df_etl_final), len(df_tr_label_amount)

# main()
