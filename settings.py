from datetime import datetime
from ReportMain import dates
import os

#  вводить в формате год - месяц - день (без нулей в начале в дне и месяце - 5, а не 05))
date_check_req = '2022-07-01'
date_start = datetime(2025, 8, 1)
date_stop = datetime(2025, 8, 31)

# выбор бд - локально или нет
# local -- vm (Соединение с базой)
db_local_vm = 'local-tc'
# prod -- test (Сохранение файлов отчетов)
folder_pt = 'test'  # prod --test

# пути создания файлов
# path_main = str(os.getcwd()) + '/' + 'static/'
path_main = '/Users/user/reportdb' + '/' + 'static/'
path_acc = path_main + '{}/db_accounts/'.format(folder_pt)
path_acc_sla = path_main + '{}/db_accounts/sla/'.format(folder_pt)
path_acc_etl = path_main + '{}/db_accounts/etl/'.format(folder_pt)
path_transf = path_main + '{}/db_transfers/'.format(folder_pt)
path_transf_sla = path_main + '{}/db_transfers/sla/'.format(folder_pt)
path_transf_etl = path_main + '{}/db_transfers/etl/'.format(folder_pt)
path_etl = path_main + '{}/db_etl/'.format(folder_pt)
path_canerr = path_main + '{}/db_can_err/'.format(folder_pt)
path_corn = path_main + '{}/db_cornelia/'.format(folder_pt)

etl_final_columns = [
    'month_dt', 'report_name', 'customer', 'section',
    'operation_name', 'id', 'done_not_done', 'not_done_type',
    'number_done', 'point',
    'date_requested', 'link', 'chat_name', 'requester_name',
    'Taken', 'Done', 'Reason', 'real_time', 'sla_time', 'is_exc'
]

etl_la_final_columns = [
    'id', 'label', 'amount',
    'alias_from', 'alias_to',
    'wallet_from', 'wallet_to', 'network',
    'stock_from', 'stock_to', 'chain'
]


def settings_from_data(date_start, date_stop):
    f_date = dates.date_report(date_start, date_stop)
    f_month_dt = date_start.replace(day=1).strftime("%Y-%m-%d")
    # Названия файлов
    f_transf_filename = dates.name_date_to_filename("transfers", date_start, date_stop)
    f_transf_filename_stv = dates.name_date_to_filename("transfers_stv", date_start, date_stop)
    f_acc_filename = dates.name_date_to_filename("accounts", date_start, date_stop)
    f_etl_filename = dates.name_date_to_filename("etl", date_start, date_stop)
    f_etl_la_filename = dates.name_date_to_filename("etl_la", date_start, date_stop)
    f_canerr_filename = dates.name_date_to_filename("canerr", date_start, date_stop)
    f_canerr_filename_stv = dates.name_date_to_filename("canerr_stv", date_start, date_stop)
    f_corn_filename = dates.name_date_to_filename("cornelia", date_start, date_stop)
    result = {
        "date": f_date,
        "month_dt": f_month_dt,
        "transf_filename": f_transf_filename,
        "transf_filename_stv": f_transf_filename_stv,
        "acc_filename": f_acc_filename,
        "etl_filename": f_etl_filename,
        "etl_la_filename": f_etl_la_filename,
        "canerr_filename": f_canerr_filename,
        "canerr_filename_stv": f_canerr_filename_stv,
        "corn_filename": f_corn_filename,
    }
    return result

