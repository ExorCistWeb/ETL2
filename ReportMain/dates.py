from datetime import datetime, timedelta


def date_report(date_from, date_to):
    date_start = (date_from - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")
    date_stop = (date_to + timedelta(days=1) - timedelta(hours=3) - timedelta(seconds=1)).strftime("%Y-%m-%d %H:%M:%S")
    start = "'{}'".format(str(date_start))
    stop = "'{}'".format(str(date_stop))
    date = [start, stop]
    return date


def date_report_last_week(date_from, date_to):
    date_start = (date_from - timedelta(days=7) - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S")
    date_stop = (date_to + timedelta(days=1) - timedelta(days=7) - timedelta(hours=3) - timedelta(seconds=1)).strftime(
        "%Y-%m-%d %H:%M:%S")
    start = "'{}'".format(str(date_start))
    stop = "'{}'".format(str(date_stop))
    date_last_week = [start, stop]
    return date_last_week


def name_date_to_filename(name, date_start, date_stop):
    date_start_file = str(date_start.day) + "-" + str(date_start.month) + "-" + str(date_start.year)[2:5]
    date_stop_file = str(date_stop.day) + "-" + str(date_stop.month) + "-" + str(date_stop.year)[2:5]
    filename = name + "_" + date_start_file + "_" + date_stop_file + ".txt"
    return filename