import pandas as pd
import settings
from ETL import regex_extract


def get_text(cursor, request_ids: list):
    query = '''
    SELECT 
        rs.request_id,
        rs.text
    FROM public."RequestSlack" rs
    WHERE rs.request_id in {}
    '''.format(tuple(request_ids))
    cursor.execute(query)
    res = cursor.fetchall()
    data = pd.DataFrame(res, columns=['id', 'text'])
    return data


def create_df_detailed(cursor, df_transfers):
    all_ids = df_transfers['id'].tolist()
    df_text = get_text(cursor, all_ids)
    df = pd.merge(
        df_text,
        df_transfers[['id', 'operation_name']],
        on='id', how='left')
    data = []
    for row in df.values:
        req_id = row[0]
        text = row[1]
        operation_name = row[2]
        if operation_name == 'mmops':
            label, amount = regex_extract.mmops_label_from_text(text)
            data += [[
                req_id, label, amount, '', '', '', '', '']]
        else:
            label_amount_list = regex_extract.transfers_label_from_text(req_id, text)
            if not label_amount_list:
                print(req_id, 'WARNING! Текст не прошел regex - ', text)
            data += [i for i in label_amount_list]
    data_to_df = pd.DataFrame(data, columns=settings.etl_la_final_columns)
    columns_transfers = [
                'id',
                'report_name', 'customer', 'section', 'operation_name', 'done_not_done', 'not_done_type',
                'date_requested', 'month_dt', 'link', 'chat_name', 'requester_name'
            ]
    df_final = pd.merge(
        data_to_df,
        df_transfers[columns_transfers],
        on='id', how='left')
    # Добавление отсутсвующих id
    list_no_in_final = list(set(df_transfers['id']) - set(df_final['id']))
    for ids in list_no_in_final:
        add_condition = df_transfers['id'] == ids
        add_row = df_transfers[add_condition][columns_transfers]
        df_final.loc[len(df_final)] = ([ids, None, None, None, None, None, None, None, None, None, None]
                                       + add_row.iloc[0, 1:12].tolist())
    # print(df_transfers.groupby('report_name')['id'].nunique())
    # print(df_final.groupby('report_name')['id'].nunique())
    return df_final
