import pandas as pd
import psycopg2
from ETL import etl_config


def get_all_req_statuses(list_id, cursor):
    """
    :param list_id: список всех id
    :param cursor: для запроса в бд
    :return: список всех статусов со временем и user
    """
    query = '''
    SELECT 
        request_id, status, date_requested, "user"
    FROM public."HistoryStatus"
    WHERE (request_id in ({})) AND (deleted = 'false') 
    ORDER BY date_requested ASC
    '''.format(str(list_id)[1:-1])
    cursor.execute(query)
    res_string = cursor.fetchall()
    if not res_string:
        return []
    else:
        return res_string


def ids_statuses(ids_list, cursor):
    """
    :param ids_list: лист всех id
    :param cursor: для запроса в бд
    :return: обрабатывает все статусы и возвращает df с id
    и строкой всех статусов в формате 'status (user - date_requested)'
    """
    string_all_statuses = get_all_req_statuses(ids_list, cursor)
    dict_statuses = {key: [] for key in ids_list}
    for i in string_all_statuses:
        status = i[1]
        date_requested = i[2]
        user = i[3]
        dict_statuses[i[0]].append('{} ({} - {})'.format(status, user, date_requested))
    data_statuses = [(key, ", ".join(str(item) for item in dict_statuses[key])) for key in dict_statuses]
    df_status = pd.DataFrame(data_statuses, columns=['id', 'statuses_string'])
    return df_status


def get_all_req_service_id(list_id, cursor):
    """
    :param list_id: список всех id
    :param cursor: для запроса в бд
    :return: список всех service_id через запятую
    """
    query = '''
    SELECT 
        request_id, reason
    FROM public."HistoryReason"
    WHERE request_id in ({})
    AND deleted = 'false' 
    AND reason IN ('Service_id_1', 'Service_id_2', 'Service_id_3')
    ORDER BY date_requested ASC
    '''.format(str(list_id)[1:-1])
    cursor.execute(query)
    res_string = cursor.fetchall()
    if not res_string:
        return []
    else:
        return res_string


def ids_service_id(ids_list, cursor):
    """
    :param ids_list: лист всех id
    :param cursor: для запроса в бд
    :return: обрабатывает все service_id и возвращает df (request_id - номера id через запятую)
    """
    string_all_service_id = get_all_req_service_id(ids_list, cursor)
    dict_service_id = {key: [] for key in ids_list}
    for i in string_all_service_id:
        reason = i[1].replace('Service_id_', '')
        dict_service_id[i[0]].append('{}'.format(reason))
    data_service_id = [(key, ", ".join(str(item) for item in dict_service_id[key])) for key in dict_service_id]
    df_service_id = pd.DataFrame(data_service_id, columns=['id', 'service_id'])
    return df_service_id


def get_user_confirmation(message):
    print(message)
    response = input()
    return response == 'ReportAnalytics'


def insert_query(
        table_name: str,
        columns: list[str]
) -> str:
    columns_in_table = [
        f'"{col}"' for col in columns
    ]
    columns_str = ', '.join(columns_in_table)
    values_str = ', '.join(['%s'] * len(columns))
    return (
        f"""
        INSERT INTO public."{table_name}" ({columns_str})
        VALUES ({values_str})
        """
    )


def insert_into_table(
        records,
        table_name: str,
        columns: list[str]
):
    try:
        db_dict = etl_config.analytical_db_dict
        conn = psycopg2.connect(**db_dict)
        cursor = conn.cursor()
        message = 'Database connection to {} - {} have been successfully installed'.format(
            db_dict['host'], db_dict['database'])
        print(message)
    except Exception as e:
        print(f'Database connection error: {str(e)}', 'error')
        raise

    try:
        batch_size = 500
        n = len(records)
        for i in range(0, n, batch_size):
            batch_records = records[i:i + batch_size]
            cursor.executemany(
                insert_query(
                    table_name=table_name,
                    columns=columns
                ),
                batch_records
            )
            conn.commit()
            print(f'Success insert {len(batch_records)} records ({round((i + batch_size)/n, 2)*100}%) in {table_name}')
    except Exception as e:
        conn.rollback()
        print(f'Error inserting in {table_name}: {str(e)}')
        raise
