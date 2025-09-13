ReportAnalytics = {
    "month_dt": "date",
    "report_name": "varchar(100)",
    "customer": "varchar(100)",
    "section": "varchar(100)",
    "operation_name": "varchar(100)",
    "id": "bigint",
    "done_not_done": "varchar(100)",
    "not_done_type": "varchar(100)",
    "number_done": "integer",
    "point": "integer",
    "date_requested": "TIMESTAMP",
    "link": "text",
    "chat_name": "varchar(100)",
    "requester_name": "varchar(100)",
    "Taken": "varchar(100)",
    "Done": "varchar(100)",
    "Reason": "varchar(100)",
    "real_time": "numeric(25, 1)",
    "sla_time": "numeric(25, 1)",
    "is_exc": "varchar(100)",
    "statuses_string": "text",
    "service_id": "varchar(100)"
}

ReportAnalyticsTransfers = {
    "id": "bigint",
    "label": "varchar(100)",
    "amount": "numeric",
    "alias_from": "varchar(100)",
    "alias_to": "varchar(100)",
    "wallet_from": "varchar(100)",
    "wallet_to": "varchar(100)",
    "network": "varchar(100)",
    "stock_from": "varchar(100)",
    "stock_to": "varchar(100)",
    "chain": "varchar(100)",
    "report_name": "varchar(100)",
    "customer": "varchar(100)",
    "section": "varchar(100)",
    "operation_name": "varchar(100)",
    "done_not_done": "varchar(100)",
    "not_done_type": "varchar(100)",
    "date_requested": "TIMESTAMP",
    "month_dt": "date",
    "link": "text",
    "chat_name": "varchar(100)",
    "requester_name": "varchar(100)"
}


def create_table_query(table_name, columns):
    query = f"CREATE TABLE {table_name} (\n"
    # Каждый столбец и его тип
    column_defs = []
    for column_name, column_type in columns.items():
        column_defs.append(f'    "{column_name}" {column_type}')
    # Объединение в одну строку
    query += ",\n".join(column_defs)
    query += "\n);"
    return query


query_report = create_table_query('"ReportAnalytics"', ReportAnalytics)
query_report_tr = create_table_query('"ReportAnalyticsTransfers"', ReportAnalyticsTransfers)

# print(query_report)
# print('\n')
# print(query_report_tr)
