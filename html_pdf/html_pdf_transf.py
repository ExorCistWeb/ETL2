import numpy as np
import pandas as pd
from ReportMain import dates
import settings

path = settings.path_transf
path_sla = settings.path_transf_sla

date_1 = settings.date_start
date_2 = settings.date_stop
date = settings.settings_from_data(date_1, date_2)['date']

prev_filename = dates.name_date_to_filename('transfers', date_1, date_2)

try:
    fileopen = open(path + prev_filename, 'r')
except IOError as e:
    print(e)
    print("Нет файла", prev_filename)
else:
    with fileopen:
        data = pd.read_csv(path + prev_filename, header=0)

man_ind = data.index[data['Name'] == 'Name-m'].tolist()[0]
gr_ind = data.index[data['Name'] == 'Name-g'].tolist()[0]
fsla_ind = data.index[data['Name'] == 'False SLA'].tolist()[0]
len_ind = len(data)

data1 = data.loc[:(man_ind-1)].copy()
data2 = data.loc[(man_ind+1):(gr_ind-1)].copy()

data3 = data.loc[gr_ind:(fsla_ind-1)].copy()
data3 = data3.rename(columns=data3.iloc[0])[1:]
data3 = data3.dropna(axis=1)

data4 = data.loc[fsla_ind:(len_ind+1)].copy()
data4 = data4.rename(columns=data4.iloc[0])[1:]
data4 = data4.dropna(axis=1)


def rename_columns_12(dataframe, transf_type):
    dataframe.rename(columns={
        'Name': '{} Transfers'.format(transf_type),
        'Req': 'Requests',
        'Oper': 'Operations',
        'Bot': 'Completed by bot',
        'Ops': 'Completed by ops',
        'Can': 'Cancel',
        'Err': 'Errors',
        'Point': 'Points',
        'Point_d': 'Points delta',
        'SLA': 'False SLA'}, inplace=True)
    return 1


def rename_columns_3(dataframe):
    dataframe.rename(columns={
        'Name-g': 'Grand Total',
        'Req': 'Requests',
        'Oper': 'Operations',
        'Suc': 'Success',
        'Done0': 'Done 0',
        'Point': 'Points',
        'Point_d': 'Points delta',
        'SLA': 'False SLA, op.',
        'SLA%': 'False SLA, %'}, inplace=True)
    return 1


def rename_columns_4(dataframe):
    dataframe.rename(columns={
        'False SLA': 'False SLA, reasons',
        'Requests': 'Requests',
        'Oper': 'Operations',
        'FALSE SLA %': 'False SLA, %'}, inplace=True)
    return 1


def drop_null(dataframe):
    for ind in dataframe.index:
        if 'Point_d' in dataframe:
            if int(dataframe['Req'][ind]) == 0 and int(dataframe['Point_d'][ind]) == 0:
                dataframe = dataframe.drop(ind, axis=0)
        else:
            if int(dataframe['Req'][ind]) == 0 :
                dataframe = dataframe.drop(ind, axis=0)
    return dataframe


def insert_index(dataframe, start_num):
    dataframe.insert(0, '', np.append(list(np.arange(start_num, start_num + len(dataframe) - 1)), ''), True)
    return 1


data1 = drop_null(data1)
insert_index(data1, 1)
data1['Name'] = data1['Name'].str.replace("'", '')
rename_columns_12(data1, 'Auto')

data2 = drop_null(data2)
insert_index(data2, len(data1))
data2['Name'] = data2['Name'].str.replace("'", '')
rename_columns_12(data2, 'Manual')

insert_index(data3, len(data1) + len(data2) - 1)
rename_columns_3(data3)

data4 = drop_null(data4)
insert_index(data4, len(data1) + len(data2) - 1 + len(data3) - 1)
rename_columns_4(data4)

# print(data1)
# print('')
# print(data2)
# print(data3)
# print(data4)

html_string = '''
<html>
  <head><title>HTML Pandas Dataframe with CSS</title></head>
  <link rel="stylesheet" type="text/css" />
  <body>
    {table}
  </body>
</html>
'''


def highlight_points(val):
    if int(val) < 0:
        return 'color: {}'.format('#ec3c34')
    elif int(val) == 0:
        return 'color: {}'.format('#c4c4c4')
    else:
        return 'color: {}'.format('#3c851d')


def format_points(val):
    if int(val) > 0:
        return '+' + val
    else:
        return val


def proc_format(val):
    if val.replace('.', '').isdigit():
        if float(val) == 0:
            return '0%'
        else:
            return '{:.1%}'.format(float(val)).replace('.0', '')
    else:
        return val


def highlight_percent(s):
    warn = (s.reset_index().index == 0)
    check = [float(item) < 0.05 for item in s]
    first = ''
    if warn[0]:
        if check[0]:
            first = 'color: #3c851d; font-weight: bold'
        else:
            first = 'color: #ec3c34; font-weight: bold'
    return [first, *['']*(len(warn)-1)]


def table_styles_12(num_last_row, case):
    table_style_12 = [
        {'selector': '', 'props': [('border-collapse', 'collapse')]},
        {'selector': 'th, td', 'props': [('font-size', '10pt'),
                                         ('font-family', 'Arial'),
                                         ('border', '1px solid silver'),
                                         ('text-align', 'center')]},
        {'selector': 'thead tr', 'props': [('height', '40px')]},
        {'selector': 'tbody tr', 'props': [('height', '22px')]},
        {'selector': 'tbody tr:nth-child({})'.format(num_last_row), 'props': [('font-weight', 'bold'),
                                                                              ('background', '#e0dcdc')]},
        {'selector': 'tbody td', 'props': [('width', '100px')]}
    ]
    columns_width_12 = [
        {'selector': 'tbody td:nth-child(1)', 'props': [('width', '25px')]},
        {'selector': 'tbody td:nth-child(2)', 'props': [('width', '150px')]},
    ]
    columns_width_3 = [
        {'selector': 'tbody td:nth-child(1)', 'props': [('width', '25px')]},
        {'selector': 'tbody td:nth-child(2)', 'props': [('width', '150px')]},
    ]
    columns_width_4 = [
        {'selector': 'thead th:nth-child(1),'
                     'thead th:nth-child(2),'
                     'thead th:nth-child(5)', 'props': [('background', '#f0ecec')]},
        {'selector': 'tbody td:nth-child(1)', 'props': [('width', '25px')]},
        {'selector': 'thead th:nth-child(2)', 'props': [('width', '150px')]},
        {'selector': 'thead th:nth-child(3), thead th:nth-child(4)', 'props': [('background', '#d0e4f4')]},
        {'selector': 'tbody tr:nth-child(1) td:nth-child(5)', 'props': [('background', '#fff4cc')]},
    ]
    if case == 12:
        columns_width = columns_width_12
    elif case == 3:
        columns_width = columns_width_3
    elif case == 4:
        columns_width = columns_width_4
    else:
        columns_width = columns_width_12
    styles = [
        *table_style_12,
        *columns_width
    ]
    return styles


header_auto = '''
<style type="text/css">
.tg  {border-collapse:collapse;border-spacing:0;
font-family:Arial;font-size:10pt;font-weight:bold;
vertical-align:middle;text-align:center;}
.tg tr {height:40px;}
.tg tr {border: 1px solid silver; border-bottom: 0px;}
.tg td {border: 1px solid silver; border-bottom: 0px;}
.tg td{overflow:hidden; word-break:normal;}
.tg th{font-weight:normal; overflow:hidden;word-break:normal;}
.tg .tg-1{background-color:#f0ecec;}
.tg .tg-2{background-color:#f0ecec;}
.tg .tg-3{background-color:#d0e4f4;}
.tg .tg-4{background-color:#d0e4f4;}
.tg .tg-5{background-color:#e0ecd4;}
.tg .tg-6{background-color:#e0ecd4;}
.tg .tg-7{background-color:#ffe4cc;}
.tg .tg-8{background-color:#ffe4cc;}
.tg .tg-9{background-color:#f0d4dc;}
.tg .tg-10{background-color:#f0ecec;}
</style>
<table class="tg" style="undefined;table-layout: fixed; width:1109px;">
<colgroup>
<col style="width: 28px">
<col style="width: 153px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
</colgroup>
<thead>
  <tr>
    <td class="tg-1"></td>
    <td class="tg-2">Auto Transfers</td>
    <td class="tg-3">Requests</td>
    <td class="tg-4">Operations</td>
    <td class="tg-5">Completed by bot</td>
    <td class="tg-6">Completed by ops</td>
    <td class="tg-7">Cancel</td>
    <td class="tg-8">Errors</td>
    <td class="tg-9" colspan="2">Points</td>
    <td class="tg-10">False SLA</td>
  </tr>
</thead>
</table>
'''

header_manual = '''
<style type="text/css">
.tg  {border-collapse:collapse;border-spacing:0;
font-family:Arial;font-size:10pt;font-weight:bold;
vertical-align:middle;text-align:center;}
.tg tr {height:40px;}
.tg tr {border: 1px solid silver; border-bottom: 0px;}
.tg td {border: 1px solid silver; border-bottom: 0px;}
.tg td{overflow:hidden; word-break:normal;}
.tg th{font-weight:normal; overflow:hidden;word-break:normal;}
.tg .tg-1{background-color:#f0ecec;}
.tg .tg-2{background-color:#f0ecec;}
.tg .tg-3{background-color:#d0e4f4;}
.tg .tg-4{background-color:#d0e4f4;}
.tg .tg-5{background-color:#e0ecd4;}
.tg .tg-6{background-color:#e0ecd4;}
.tg .tg-7{background-color:#ffe4cc;}
.tg .tg-8{background-color:#ffe4cc;}
.tg .tg-9{background-color:#f0d4dc;}
.tg .tg-10{background-color:#f0ecec;}
</style>
<table class="tg" style="undefined;table-layout: fixed; width:1109px;">
<colgroup>
<col style="width: 28px">
<col style="width: 153px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
</colgroup>
<thead>
  <tr>
    <td class="tg-1"></td>
    <td class="tg-2">Manual Transfers</td>
    <td class="tg-3">Requests</td>
    <td class="tg-4">Operations</td>
    <td class="tg-5">Completed by bot</td>
    <td class="tg-6">Completed by ops</td>
    <td class="tg-7">Cancel</td>
    <td class="tg-8">Errors</td>
    <td class="tg-9" colspan="2">Points</td>
    <td class="tg-10">False SLA</td>
  </tr>
</thead>
</table>
'''

header_total = '''
<style type="text/css">
.tg  {border-collapse:collapse;border-spacing:0;
font-family:Arial;font-size:10pt;font-weight:bold;
vertical-align:middle;text-align:center;}
.tg tr {height:40px;}
.tg tr {border: 1px solid silver; border-bottom: 0px;}
.tg td {border: 1px solid silver; border-bottom: 0px;}
.tg td{overflow:hidden; word-break:normal;}
.tg th{font-weight:normal; overflow:hidden;word-break:normal;}
.tg .tgg-1{background-color:#f0ecec;}
.tg .tgg-2{background-color:#f0ecec;}
.tg .tgg-3{background-color:#d0e4f4;}
.tg .tgg-4{background-color:#d0e4f4;}
.tg .tgg-5{background-color:#e0ecd4;}
.tg .tgg-6{background-color:#ffe4cc;}
.tg .tgg-7{background-color:#f0d4dc;}
.tg .tgg-8{background-color:#f0ecec;}
.tg .tgg-9{background-color:#f0ecec;}
</style>
<table class="tg" style="undefined;table-layout: fixed; width:1006px;">
<colgroup>
<col style="width: 28px">
<col style="width: 153px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
<col style="width: 103px">
</colgroup>
<thead>
  <tr>
    <td class="tgg-1"></td>
    <td class="tgg-2">Grand Total</td>
    <td class="tgg-3">Requests</td>
    <td class="tgg-4">Operations</td>
    <td class="tgg-5">Success</td>
    <td class="tgg-6">Done 0</td>
    <td class="tgg-7" colspan="2">Points</td>
    <td class="tgg-8">False SLA, op.</td>
    <td class="tgg-9">False SLA, %</td>
  </tr>
</thead>
</table>
'''



with open('table_transf.html', 'w') as file:
    # запись первой части таблицы
    file.write(header_auto)
    file.write(html_string.format(table=data1.style.applymap(highlight_points, subset=['Points delta'])
                                  .set_table_styles(table_styles_12(len(data1), 12))
                                  .format(format_points, subset=['Points delta'])
                                  .hide(axis='index').hide(axis='columns')
                                  .to_html()))
    # запись пробела
    file.write('<div style="height:22px; width:100%; clear:both;"></div>')
    # запись второй части таблицы
    if len(data2) > 1:
        file.write(header_manual)
        file.write(html_string.format(table=data2.style.applymap(highlight_points, subset=['Points delta'])
                                      .set_table_styles(table_styles_12(len(data2), 12))
                                      .format(format_points, subset=['Points delta'])
                                      .hide(axis='index').hide(axis='columns')
                                      .to_html()))
    else:
        print('No manual requests')
    # запись пробела
    # file.write('<div style="height:22px; width:100%; clear:both;"></div>')
    # # запись третьей части таблицы
    # file.write(header_total)
    # file.write(html_string.format(table=data3.style.applymap(highlight_points, subset=['Points delta'])
    #                               .set_table_styles(table_styles_12(len(data3), 3))
    #                               .format(format_points, subset=['Points delta'])
    #                               .format(proc_format, subset=['False SLA, %'])
    #                               .hide(axis='index').hide(axis='columns')
    #                               .to_html()))
    # # запись пробела
    # file.write('<div style="height:22px; width:100%; clear:both;"></div>')
    # # запись четвертой части таблицы
    # file.write(html_string.format(table=data4.style
    #                               .apply(highlight_percent, subset=['False SLA, %'])
    #                               .format(proc_format, subset=['False SLA, %'])
    #                               .set_table_styles(table_styles_12(len(data4), 4)).hide(axis='index')
    #                               .to_html()))

import pdfkit

options = {
    'page-size': 'A4',
    'orientation': 'landscape',
    'margin-left': '25mm',
    'margin-top': '25mm'
}
pdfkit.from_file('table_transf.html', '/Users/user/Downloads/{}.pdf'.format(prev_filename), options=options)
