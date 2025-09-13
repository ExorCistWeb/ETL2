import numpy as np
import pandas as pd
from ReportMain import dates
import settings
from ReportAcc import operations_acc
from datetime import datetime

path = settings.path_acc
path_sla = settings.path_transf_sla

date_1 = settings.date_start
date_2 = settings.date_stop
filename = settings.settings_from_data(date_1, date_2)['acc_filename']

prev_filename = dates.name_date_to_filename('accounts', date_1, date_2)
pdf_filename = prev_filename.replace('.txt', '')
print(prev_filename, '\n')
try:
    fileopen = open(path + prev_filename, 'r')
except IOError as e:
    print(e)
    print("Нет файла", prev_filename)
else:
    with fileopen:
        data = pd.read_csv(path + prev_filename, header=0, keep_default_na=False, na_values=[""])


def drop_total_null(dataframe):
    for ind in dataframe.index:
        value1 = dataframe['Total req'][ind]
        value2 = dataframe['Points_d'][ind]
        if value1 == '0' and value2 == '0' and dataframe['Operation'][ind] != 'Total':
            dataframe = dataframe.drop(ind, axis=0)
    return dataframe


def drop_tc_bq_null(dataframe, case):
    for ind in dataframe.index:
        if case == 'TC':
            value1 = dataframe['TC req'][ind]
            value2 = dataframe['TC Points_d'][ind]
            value3 = dataframe['BQ-TC req'][ind]
            value4 = dataframe['BQ-TC Points_d'][ind]
            check = [value1, value2, value3, value4]
            if check == ['0'] * 4 and dataframe['Operation'][ind] != 'Total':
                dataframe = dataframe.drop(ind, axis=0)
        elif case == 'BQ':
            value1 = dataframe['BQ req'][ind]
            value2 = dataframe['BQ Points_d'][ind]
            check = [value1, value2]
            if check == ['0'] * 2 and dataframe['Operation'][ind] != 'Total':
                dataframe = dataframe.drop(ind, axis=0)
        else:
            return 0
    return dataframe


def drop_tc_bq_sla(dataframe, name):
    for ind in dataframe.index:
        if dataframe[name + ' sla'][ind] == '0':
            dataframe = dataframe.drop(ind, axis=0)
    dataframe_new = dataframe.iloc[:, 0:8].fillna('')
    return dataframe_new


data.rename(columns={'Red operations': 'Operation'}, inplace=True)
data = drop_total_null(data)
# print(data.columns)

red_ind = data.index[data['Operation'] == 'Yellow operations'].tolist()[0]
yel_ind = data.index[data['Operation'] == 'Green operations'].tolist()[0]
gre_ind = data.index[data['Operation'] == 'Orchestator operations'].tolist()[0]
orc_ind = data.index[data['Operation'] == 'Auto'].tolist()[0]

data_raw = {
    'red': data.loc[:(red_ind - 1)],
    'yellow': data.loc[(red_ind + 1):(yel_ind - 1)],
    'green': data.loc[(yel_ind + 1):(gre_ind - 1)],
    'orch': data.loc[(gre_ind + 1):(orc_ind - 1)],
    'transf': data.loc[orc_ind:(orc_ind + 6)],
    'sla': data.loc[(orc_ind + 7):(orc_ind + 11)],
    'total': data.loc[(orc_ind + 12):(orc_ind + 14)]
}


def rename_oper(dataframe):
    time_data = []
    for ind in dataframe.index:
        value = dataframe['Operation'][ind].replace('_low', '')
        if value in operations_acc.dict_acc_names.keys():
            dataframe['Operation'][ind] = operations_acc.dict_acc_names[value]
        if value != 'Total':
            time_data += [operations_acc.dict_acc_text_sla[value]]
        else:
            time_data += ['']
    dataframe.insert(1, 't_sla', time_data, True)
    return dataframe


tc_columns = [0] + list(range(8, 15)) + list(range(22, 29))
bq_columns = [0] + list(range(15, 36))

data_tc = {}
data_bq = {}
for key in data_raw:
    data_tc[key] = data_raw[key].iloc[:, tc_columns]
    data_bq[key] = data_raw[key].iloc[:, bq_columns]
    if key == 'transf':
        data_tc[key] = data_tc[key].dropna(axis=1).copy()
        data_tc[key].insert(1, 't_sla', [''] * len(data_tc[key]), True)
        data_tc[key]['Operation'] = data_tc[key]['Operation'] \
            .map({'mmops': 'Returning funds to H', 'custom': 'Custom'}).fillna(data_tc[key]['Operation'])
        data_bq[key] = pd.DataFrame()
    elif key == 'sla':
        data_tc[key] = drop_tc_bq_sla(data_tc[key], 'TC').copy()
        data_bq[key] = drop_tc_bq_sla(data_bq[key], 'BQ').copy()
        data_tc[key].insert(1, 't_sla', [''] * len(data_tc[key]), True)
        data_bq[key].insert(1, 't_sla', [''] * len(data_bq[key]), True)
        rename_col_sla = {'Ops exceed': 'Ops exceeded SLA time',
                          'Add req': 'Additional requests (Y1, Y13, Y-RF1, G5)',
                          'Orch lag': 'Orchestrator lag'}
        data_tc[key]['Operation'] = data_tc[key]['Operation'] \
            .map(rename_col_sla).fillna(data_tc[key]['Operation'])
        data_bq[key]['Operation'] = data_bq[key]['Operation'] \
            .map(rename_col_sla).fillna(data_bq[key]['Operation'])
    elif key == 'total':
        data_tc[key] = data_tc[key].dropna(axis=1).copy()
        data_bq[key] = data_bq[key].drop(data_bq[key][data_bq[key]['Operation'] == 'Transfers'].index,
                                         axis=0).dropna(axis=1).copy()
        data_tc[key].insert(1, 't_sla', [''] * len(data_tc[key]), True)
        data_bq[key].insert(1, 't_sla', [''] * len(data_bq[key]), True)
        rename_col_tot = {'Account': 'Account operations'}
        data_tc[key]['Operation'] = data_tc[key]['Operation'] \
            .map(rename_col_tot).fillna(data_tc[key]['Operation'])
        data_bq[key]['Operation'] = data_bq[key]['Operation'] \
            .map(rename_col_tot).fillna(data_bq[key]['Operation'])
    else:
        data_tc[key] = drop_tc_bq_null(data_tc[key], 'TC').copy()
        data_bq[key] = drop_tc_bq_null(data_bq[key], 'BQ').copy()
        data_tc[key] = rename_oper(data_tc[key])
        data_bq[key] = rename_oper(data_bq[key])


def partial_sum(ind_list):
    a = []
    for i in range(0, len(ind_list)):
        a += [sum(ind_list[j] for j in range(0, i + 1)) - i]
    return a


data_tc_ind = []
data_bq_ind = []
for key in data_raw:
    data_tc_ind += [len(data_tc[key])]
    data_bq_ind += [len(data_bq[key]) if key != 'transf' else 1]

tc_ind = partial_sum(data_tc_ind)
bq_ind = partial_sum(data_bq_ind)


def insert_index(dataframe, df_ind):
    dataframe['red'].insert(0, '', np.append(list(np.arange(1, df_ind[0])), ''), True)
    dataframe['yellow'].insert(0, '', np.append(list(np.arange(df_ind[0], df_ind[1])), ''), True)
    dataframe['green'].insert(0, '', np.append(list(np.arange(df_ind[1], df_ind[2])), ''), True)
    dataframe['orch'].insert(0, '', np.append(list(np.arange(df_ind[2], df_ind[3])), ''), True)
    dataframe['transf'].insert(0, '', np.append(list(np.arange(df_ind[3], df_ind[4])), ''), True)
    dataframe['sla'].insert(0, '', np.append(list(np.arange(df_ind[4], df_ind[5])), ''), True)
    dataframe['total'].insert(0, '', np.append(list(np.arange(df_ind[5], df_ind[6])), ''), True)


insert_index(data_tc, tc_ind)
insert_index(data_bq, bq_ind)

for i in range(3, 9):
    data_tc['total'].iloc[-1, i] = str(int(float((data_tc['total'].iloc[-1, i]))))

data_tc['total'].iloc[-1, 9] = data_tc['total'].iloc[-1, 9].replace('.0', '')
data_bq['total'].iloc[-1, 9] = data_bq['total'].iloc[-1, 9].replace('.0', '')


# print('TC')
# for key in data_tc:
#     print(data_tc[key])
#
# print('')
# print('BQ')
# for key in data_bq:
#     print(data_bq[key])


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


def highlight_na(val):
    if val == 'N/A' or val == '-':
        return 'background-color: #f0ecec'
    else:
        return ''


def highlight_percent(s):
    warn = (s.reset_index().index == 0)
    check = [float(item) < 0.05 for item in s]
    first = ''
    if warn[0]:
        if check[0]:
            first = 'color: #3c851d; font-weight: bold; background: #fff4cc;'
        else:
            first = 'color: #ec3c34; font-weight: bold; background: #fff4cc;'
    return [first, *[''] * (len(warn) - 1)]


def table_styles(num_last_row):
    table_style = [
        {'selector': '', 'props': [('border-collapse', 'collapse'),
                                   ('width', 'max-content')]},
        {'selector': 'th, td', 'props': [('font-size', '10pt'),
                                         ('font-family', 'Arial'),
                                         ('border', '1px solid silver'),
                                         ('text-align', 'center')]},
        {'selector': 'tbody tr', 'props': [('height', '21px')]},
        {'selector': 'tbody tr:nth-child({})'.format(num_last_row), 'props': [('font-weight', 'bold'),
                                                                              ('background', '#e0dcdc')]},
    ]
    columns_width = [
        {'selector': 'tbody td:nth-child(1)', 'props': [('width', '25px')]},
        {'selector': 'tbody td:nth-child(2)', 'props': [('width', '284px'),
                                                        ('font-weight', 'bold'),
                                                        ('text-align', 'left'),
                                                        ('margin-left', '10px')]},
        {'selector': 'tbody td:nth-child(3)', 'props': [('width', '58px')]},
        {'selector': 'tbody td:nth-child(4), '
                     'tbody td:nth-child(5), '
                     'tbody td:nth-child(6)', 'props': [('width', '61px')]},
        {'selector': 'tbody td:nth-child(7), '
                     'tbody td:nth-child(8),'
                     'tbody td:nth-child(9),'
                     'tbody td:nth-child(10)', 'props': [('width', '49px')]},
        {'selector': 'tbody td:nth-child(11), '
                     'tbody td:nth-child(12), '
                     'tbody td:nth-child(13)', 'props': [('width', '61px')]},
        {'selector': 'tbody td:nth-child(14), '
                     'tbody td:nth-child(15),'
                     'tbody td:nth-child(16),'
                     'tbody td:nth-child(17)', 'props': [('width', '49px')]},
        {'selector': 'tbody td:nth-child(18), '
                     'tbody td:nth-child(19), '
                     'tbody td:nth-child(20)', 'props': [('width', '61px')]},
        {'selector': 'tbody td:nth-child(21), '
                     'tbody td:nth-child(22),'
                     'tbody td:nth-child(23),'
                     'tbody td:nth-child(24)', 'props': [('width', '49px')]}
    ]
    styles = [
        *table_style,
        *columns_width
    ]
    return styles


html_string = '''
<html>
  <head><title>HTML Pandas Dataframe with CSS</title></head>
  <link rel="stylesheet" type="text/css" />
  <body style = "width: max-content;">
    {table}
  </body>
</html>
'''


def header_row(key, case):
    colour = {
        'red': '#f8cccc',
        'yellow': '#fff4cc',
        'green': '#e0ecd4',
        'orch': '#d0dcfc',
        'transf': '#f0d4dc',
        'sla': '#f0ecec',
        'total': '#f0ecec'
    }
    text = {
        'red': 'Red operations',
        'yellow': 'Yellow operations',
        'green': 'Green operations',
        'orch': 'Orchestator operations',
        'transf': 'Transfers',
        'sla': 'False SLA',
        'total': 'Grand Total'
    }
    if key in ['red', 'yellow', 'green', 'orch']:
        len = '1177' if case == 'tc' else '1577'
    else:
        len = '777' if case == 'tc' else '777'
    row = '''
    </thead>
    <div style="height:22px; width:{}px; font-size:10pt; font-family:Arial; background:{};
    display: table-cell; vertical-align: middle; margin-left:50px;
    font-weight: bold;">
    <div style="margin-left:30px;">
    {}
    </div>
    </div>
    </thead>
    '''.format(len, colour[key], text[key])
    return row


def name_to_str(a):
    b1 = a.partition('_')[0]
    b2 = a.partition('_')[2]
    c1 = datetime.strptime(b1, "%d-%m-%y").strftime("%d %B %y")
    c2 = datetime.strptime(b2, "%d-%m-%y").strftime("%d %B %y")
    string = c1 + ' to ' + c2
    return string


# &#8470;
# .tg tr {height:22px;}
# title_date = prev_filename.replace('.txt', '').replace('accounts_', '').replace('-', '/').replace('_', ' - ')
title_date = name_to_str(prev_filename.replace('.txt', '').replace('accounts_', ''))
print(title_date)
header_tc = '''
<style type="text/css">
.tg  {border-collapse:collapse;border-spacing:0;
font-family:Arial;font-size:10pt;font-weight:bold;
vertical-align:middle;text-align:center;}
.tg tr {height:22px;}
.tg tr {border: 1px solid silver;}
.tg td {border: 1px solid silver;}
.tg td{overflow:hidden; word-break:normal;}
.tg th{font-weight:normal; overflow:hidden;word-break:normal;}
.tg .tg-xkcf{background-color:#f0ecec;}
.tg .tg-8gqp{background-color:#f0ecec;}
.tg .tg-4y2a{background-color:#f0ecec;}
.tg .tg-id45{background-color:#ffcc9c;}
.tg .tg-6k2w{background-color:#e0dcdc;}
.tg .tg-w1am{background-color:#e0dcdc;vertical-align:bottom}
.tg .tg-3olz{background-color:#fff4cc;}
.tg .tg-0dg2{background-color:#f0ecec;vertical-align:middle}
.tg .tg-29ql{background-color:#e0dcdc;}
.tg .tg-e8rf{background-color:#e0dcdc;}
</style>
<table class="tg" style="undefined;table-layout: fixed; width:1177px;">
<colgroup>
<col style="width: 28px">
<col style="width: 287px">
<col style="width: 61px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
</colgroup>
<thead>
  <tr>
    <td class="tg-6k2w" colspan="2" rowspan="2"><span style="font-weight:700;font-style:normal">Report for </span><br><span style="font-weight:700;font-style:normal"> %%% </span></td>
    <td class="tg-w1am" rowspan="3">Target SLA</td>
    <td class="tg-id45" colspan="7">TC</td>
    <td class="tg-3olz" colspan="7">BQ (TC)</td>
  </tr>
  <tr>
    <td class="tg-0dg2" colspan="2">Total</td>
    <td class="tg-0dg2">Done 0</td>
    <td class="tg-xkcf" colspan="2" rowspan="2"><span style="font-weight:700;font-style:normal">Points</span></td>
    <td class="tg-xkcf" colspan="2"><span style="font-weight:bold">False SLA</span></td>
    <td class="tg-0dg2" colspan="2">Total</td>
    <td class="tg-0dg2">Done 0</td>
    <td class="tg-0dg2" colspan="2" rowspan="2">Points</td>
    <td class="tg-0dg2" colspan="2">False SLA</td>
  </tr>
  <tr>
    <td class="tg-29ql">&#8470;</td>
    <td class="tg-e8rf">Operation</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-0dg2">Op.</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-4y2a">Op.</td>
    <td class="tg-4y2a">Op.,%</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-0dg2">Op.</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-8gqp">Op.</td>
    <td class="tg-4y2a">Op.,%</td>
  </tr>
</thead>
</table>
'''.replace('%%%', title_date)

header_bq = '''
<style type="text/css">
.tg  {border-collapse:collapse;border-spacing:0;
font-family:Arial;font-size:10pt;font-weight:bold;
vertical-align:middle;text-align:center;}
.tg tr {height:22px;}
.tg tr {border: 1px solid silver;}
.tg td {border: 1px solid silver;}
.tg td{overflow:hidden; word-break:normal;}
.tg th{font-weight:normal; overflow:hidden;word-break:normal;}
.tg .tg-xkcf{background-color:#f0ecec;}
.tg .tg-8gqp{background-color:#f0ecec;}
.tg .tg-4y2a{background-color:#f0ecec;}
.tg .tg-id45{background-color:#98c47c;}
.tg .tg-6k2w{background-color:#e0dcdc;}
.tg .tg-w1am{background-color:#e0dcdc;vertical-align:bottom}
.tg .tg-3olz{background-color:#fff4cc;}
.tg .tg-3olx{background-color:#b8d4ac;}
.tg .tg-0dg2{background-color:#f0ecec;vertical-align:middle}
.tg .tg-29ql{background-color:#e0dcdc;}
.tg .tg-e8rf{background-color:#e0dcdc;}
</style>
<table class="tg" style="undefined;table-layout: fixed;">
<colgroup>
<col style="width: 28px">
<col style="width: 287px">
<col style="width: 61px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 64px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
<col style="width: 52px">
</colgroup>
<thead>
  <tr>
    <td class="tg-6k2w" colspan="2" rowspan="2"><span style="font-weight:700;font-style:normal">Report for </span><br><span style="font-weight:700;font-style:normal"> %%% </span></td>
    <td class="tg-w1am" rowspan="3">Target SLA</td>
    <td class="tg-id45" colspan="7">BQ Total</td>
    <td class="tg-3olz" colspan="7">BQ (TC)</td>
    <td class="tg-3olx" colspan="7">BQ (external)</td>
  </tr>
  <tr>
    <td class="tg-0dg2" colspan="2">Total</td>
    <td class="tg-0dg2">Done 0</td>
    <td class="tg-xkcf" colspan="2" rowspan="2"><span style="font-weight:700;font-style:normal">Points</span></td>
    <td class="tg-xkcf" colspan="2"><span style="font-weight:bold">False SLA</span></td>
    <td class="tg-0dg2" colspan="2">Total</td>
    <td class="tg-0dg2">Done 0</td>
    <td class="tg-0dg2" colspan="2" rowspan="2">Points</td>
    <td class="tg-0dg2" colspan="2">False SLA</td>
    <td class="tg-0dg2" colspan="2">Total</td>
    <td class="tg-0dg2">Done 0</td>
    <td class="tg-0dg2" colspan="2" rowspan="2">Points</td>
    <td class="tg-0dg2" colspan="2">False SLA</td>
  </tr>
  <tr>
    <td class="tg-29ql">&#8470;</td>
    <td class="tg-e8rf">Operation</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-0dg2">Op.</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-4y2a">Op.</td>
    <td class="tg-4y2a">Op.,%</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-0dg2">Op.</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-8gqp">Op.</td>
    <td class="tg-4y2a">Op.,%</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-0dg2">Op.</td>
    <td class="tg-0dg2">Req.</td>
    <td class="tg-4y2a">Op.</td>
    <td class="tg-4y2a">Op.,%</td>
  </tr>
</thead>
</table>
'''.replace('%%%', title_date)

# в таблицу сла
# {'selector': 'tbody tr:nth-child({})'.format(num_last_row), 'props': [('height', '37px'),('white-space', 'normal')]},
print(data_bq['red'].columns)
print(data_raw.keys())


with open('table_tc.html', 'w') as file:
    file.write(header_tc)
    for key in data_raw:
        if len(data_tc[key]) > 1:
            if key in ['red', 'yellow', 'green', 'orch']:
                file.write(header_row(key, 'tc'))
                file.write(html_string.format(table=data_tc[key]
                                              .style.set_table_styles(table_styles(len(data_tc[key])))
                                              .applymap(highlight_points, subset=['TC Points_d', 'BQ-TC Points_d'])
                                              .format(format_points, subset=['TC Points_d', 'BQ-TC Points_d'])
                                              .format(proc_format, subset=['Tc sla %', 'BQ-TC sla %'])
                                              .applymap(highlight_na,
                                                        subset=['t_sla', 'TC sla', 'Tc sla %', 'BQ-TC sla',
                                                                'BQ-TC sla %'])
                                              .hide(axis='index').hide(axis='columns')
                                              .to_html(header=False, index=False)))
                file.write('<div style="height:22px; width:100%; clear:both;"></div>')
            elif key == 'sla':
                file.write(header_row(key, 'tc'))
                file.write(html_string.format(table=data_tc[key]
                                              .style.set_table_styles(table_styles(len(data_tc[key])))
                                              .format(proc_format, subset=['Tc sla %'])
                                              .apply(highlight_percent, subset=['Tc sla %'])
                                              .hide(axis='index').hide(axis='columns')
                                              .to_html(header=False, index=False)))
                file.write('<div style="height:22px; width:100%; clear:both;"></div>')
            else:
                file.write(header_row(key, 'tc'))
                file.write(html_string.format(table=data_tc[key]
                                              .style.set_table_styles(table_styles(len(data_tc[key])))
                                              .applymap(highlight_points, subset=['TC Points_d'])
                                              .format(format_points, subset=['TC Points_d'])
                                              .format(proc_format, subset=['Tc sla %'])
                                              .hide(axis='index').hide(axis='columns')
                                              .to_html(header=False, index=False)))
                file.write('<div style="height:22px; width:100%; clear:both;"></div>')

print(data_tc['total'].columns)

with open('table_bq.html', 'w') as file:
    file.write(header_bq)
    for key in data_raw:
        if len(data_bq[key]) > 1:
            if key in ['red', 'yellow', 'green', 'orch']:
                file.write(header_row(key, 'bq'))
                file.write(html_string.format(table=data_bq[key]
                                              .style.set_table_styles(table_styles(len(data_bq[key])))
                                              .applymap(highlight_points,
                                                        subset=['BQ Points_d', 'BQ-TC Points_d', 'BQ-EX Points_d'])
                                              .format(format_points,
                                                      subset=['BQ Points_d', 'BQ-TC Points_d', 'BQ-EX Points_d'])
                                              .format(proc_format, subset=['BQ sla %', 'BQ-TC sla %', 'BQ-EX sla %'])
                                              .applymap(highlight_na, subset=['t_sla', 'BQ sla', 'BQ sla %',
                                                                              'BQ-TC sla', 'BQ-TC sla %',
                                                                              'BQ-EX sla', 'BQ-EX sla %'])
                                              .hide(axis='index').hide(axis='columns')
                                              .to_html(header=False, index=False)))
                file.write('<div style="height:22px; width:100%; clear:both;"></div>')
            elif key == 'sla':
                file.write(header_row(key, 'bq'))
                file.write(html_string.format(table=data_bq[key]
                                              .style.set_table_styles(table_styles(len(data_bq[key])))
                                              .format(proc_format, subset=['BQ sla %'])
                                              .apply(highlight_percent, subset=['BQ sla %'])
                                              .hide(axis='index').hide(axis='columns')
                                              .to_html(header=False, index=False)))
                file.write('<div style="height:22px; width:100%; clear:both;"></div>')
            else:
                file.write(header_row(key, 'bq'))
                file.write(html_string.format(table=data_bq[key]
                                              .style.set_table_styles(table_styles(len(data_bq[key])))
                                              .applymap(highlight_points, subset=['BQ Points_d'])
                                              .format(format_points, subset=['BQ Points_d'])
                                              .format(proc_format, subset=['BQ sla %'])
                                              .hide(axis='index').hide(axis='columns')
                                              .to_html(header=False, index=False)))
                file.write('<div style="height:22px; width:100%; clear:both;"></div>')

import pdfkit

options_tc = {
    'page-size': 'A3',
    'orientation': 'portrait',
    'margin-left': '25mm',
    'margin-top': '25mm'
}
pdfkit.from_file('table_tc.html', '/Users/user/Downloads/tc_{}.pdf'
                 .format(pdf_filename.replace('accounts_', '')),
                 options=options_tc)

options_bq = {
    'page-size': 'A3',
    'orientation': 'landscape',
    'margin-left': '20mm',
    'margin-top': '10mm'
}
pdfkit.from_file('table_bq.html', '/Users/user/Downloads/bq_{}.pdf'
                 .format(pdf_filename.replace('accounts_', '')),
                         options=options_bq)
