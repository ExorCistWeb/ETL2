from ReportTransf import can_err, transfer
from ReportAcc import account
from ETL import etl
import settings


def load_data(date_start, date_stop):
    date = settings.settings_from_data(date_start, date_stop)['date']

    month_dt = settings.settings_from_data(date_start, date_stop)['month_dt']
    transf_filename = settings.settings_from_data(date_start, date_stop)['transf_filename']
    transf_filename_stv = settings.settings_from_data(date_start, date_stop)['transf_filename_stv']
    acc_filename = settings.settings_from_data(date_start, date_stop)['acc_filename']
    etl_filename = settings.settings_from_data(date_start, date_stop)['etl_filename']
    etl_la_filename = settings.settings_from_data(date_start, date_stop)['etl_la_filename']
    canerr_filename = settings.settings_from_data(date_start, date_stop)['canerr_filename']
    canerr_filename_stv = settings.settings_from_data(date_start, date_stop)['canerr_filename_stv']

    # Ошибки трансферов
    print('Сбор данных canerr')
    can_err.main(date, 'all', canerr_filename)
    can_err.main(date, 'stv', canerr_filename_stv)
    # Трансферы
    print('Сбор данных transfer')
    transfer.main(date, date_start, date_stop, month_dt, transf_filename, transf_filename_stv)
    # Аккаунты
    print('Сбор данных account')
    account.main(date, date_start, date_stop, month_dt, acc_filename, transf_filename)

    # Запуск ETL
    len_report, len_report_tr = etl.main(transf_filename, acc_filename, etl_filename, etl_la_filename)
    return len_report, len_report_tr


# Запуск ETL процесса
len_report, len_report_tr = load_data(settings.date_start, settings.date_stop)