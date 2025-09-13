import connection
import settings
from ReportManual import db_mistakes_func

conn = connection.cred(settings.db_local_vm)
cursor = conn.cursor()
date = settings.settings_from_data(settings.date_start, settings.date_stop)['date']


print("Combo Done with Not done status")
data_done_not_done = db_mistakes_func.create_dataframe(db_mistakes_func.combo_done_not_done(date))
print("Done without number operations")
data_done_without_number = db_mistakes_func.create_dataframe(db_mistakes_func.done_without_number(date))
print("No done status")
data_no_done = db_mistakes_func.create_dataframe(db_mistakes_func.no_done(date))
print("No taken status")
data_no_taken = db_mistakes_func.create_dataframe(db_mistakes_func.no_taken(date))
print("No taken/done status, but white check")
data_white_check = db_mistakes_func.create_dataframe(db_mistakes_func.no_taken_white_check(date))
print("No Done 0 reason")
data_no_done0_reason = db_mistakes_func.create_dataframe(db_mistakes_func.no_done0_reason(date))
print("Not done without 0 ")
data_not_done_without_0 = db_mistakes_func.create_dataframe(db_mistakes_func.not_done_without_0(date))
print("STV transfers to delete Manual status")
data_stv_manual = db_mistakes_func.create_dataframe(db_mistakes_func.stv_manual_to_delete(date))

# Исправление дублей статусов Done + Not Done
if not data_done_not_done.empty:
    db_mistakes_func.edit_done_with_no_done(data_done_not_done)

# Исправление Not done without 0
if not data_not_done_without_0.empty:
    db_mistakes_func.edit_not_done_without_0(data_not_done_without_0)

# Исправление No taken/done status, but white check
# Это white check от оператора, когда бот не поставил
if not data_white_check.empty:
    db_mistakes_func.edit_data_white_check(data_white_check)

# Исправление No Done 0 reason
if not data_no_done0_reason.empty:
    db_mistakes_func.edit_no_done0_reason(data_no_done0_reason, date)

# Удаление Manual в трансферах из stv
if not data_stv_manual.empty:
    db_mistakes_func.edit_stv_manual(data_stv_manual)

# Это запускаю только при сборке месячного отчета
if settings.date_start.day == 1 and (settings.date_stop - settings.date_start).days > 26:
    print("Done in this month, but requested in PREVIOUS")
    data_done_next_month = db_mistakes_func.create_dataframe(
        db_mistakes_func.done_next_month(date), 1)
# Исправление date_req для реквестов, завершенных в текущем месяце, но запрошенных раньше
    if not data_done_next_month.empty:
        db_mistakes_func.edit_date_requested(data_done_next_month, date)
else:
    print("Done in this month, but requested in PREVIOUS - CAN SEE ONLY IN MONTH REPORT")

