import pandas as pd
import numpy as np
from ReportMain import dates
import settings
from ReportTransf import operations_tr

path = settings.path_canerr
path_sla = settings.path_transf_sla

op_am = operations_tr.oper_auto_manual
op_m = op_am + ["'mmops'", "'custom'"]

canerr_list = ["Canceled by customer", "Insufficient funds", "Failed", "No wl", "Transfers disabled",
               "Transfers forbidden",
               "Duplicate", "Fee error", "Other reason"]
canerr_dict = dict(zip(canerr_list, [0] * 9))

a_dict = dict.fromkeys(op_am, canerr_dict)
m_dict = dict.fromkeys(op_m, canerr_dict)

df_a = pd.DataFrame(a_dict).T
df_m = pd.DataFrame(m_dict).T

date_1 = settings.date_start
date_2 = settings.date_stop

prev_filename = dates.name_date_to_filename('canerr', date_1, date_2)
print(prev_filename, '\n')
try:
    fileopen = open(path + prev_filename, 'r')
except IOError as e:
    print(e)
    print("Нет файла", prev_filename)
else:
    with fileopen:
        data_read = pd.read_csv(path + prev_filename,
                                skiprows=1, header=None)
data_read.columns = ['nu', 'name', 'nu1', 'type', 'count']
index_manual = data_read.index[data_read['nu'] == 'Manual'].tolist()[0]
data_a = data_read.loc[:index_manual - 1]
data_m = data_read.loc[index_manual + 1:]


# ---------


def from_file_to_data(dataframe, df_new):
    data = dataframe.values.tolist()
    for i in range(len(data)):
        data[i][1] = "'" + data[i][1].replace('Cancel', '').replace('Error', '')\
            .replace(' ', '').replace('(', '').replace(')', '').replace('stv', ' stv') + "'"

    for i in range(0, len(data)):
        df_new.loc[data[i][1], data[i][3]] += data[i][4]
    return df_new


def insert_index(dataframe, start_num):
    dataframe.insert(0, '', np.append(list(np.arange(start_num, start_num + len(dataframe) - 1)), ''), True)
    return 1


data1 = from_file_to_data(data_a, df_a)
data2 = from_file_to_data(data_m, df_m)


def prepare_data(data_to, new_name, number):
    data_to = data_to.loc[~(data_to == 0).all(axis=1)]
    data_to = data_to.reset_index()
    data_to.loc['total'] = data_to.sum()
    data_to.loc[data_to.index[-1], 'index'] = 'Total'
    insert_index(data_to, number)
    data_to['index'] = data_to['index'].str.replace("'", '')
    data_to.rename(columns={'index': '{}'.format(new_name)}, inplace=True)
    return data_to


data_for_columns = pd.concat([data1, data2])

data1 = data1.loc[:, (data_for_columns != 0).any(axis=0)]
data2 = data2.loc[:, data1.columns]

data1 = prepare_data(data1, 'Auto Transfers', 1)
data2 = prepare_data(data2, 'Manual Transfers', len(data1))

html_string = '''
<html>
  <head><title>HTML Pandas Dataframe with CSS</title></head>
  <link rel="stylesheet" type="text/css" />
  <body>
    {table}
  </body>
</html>
'''


def highlight_not_zero(val):
    if not isinstance(val, str) and val != '' and int(val) != 0:
        return 'background: #fff4cc'
    else:
        return ''


def table_styles(num_last_row):
    table_style = [
        {'selector': '', 'props': [('border-collapse', 'collapse')]},
        {'selector': 'th, td', 'props': [('font-size', '10pt'),
                                         ('font-family', 'Arial'),
                                         ('border', '1px solid silver'),
                                         ('text-align', 'center')]},
        {'selector': 'thead tr', 'props': [('background', '#ffe4cc')]},
        {'selector': 'thead th:nth-child(1), thead th:nth-child(2)', 'props': [('background', '#f0ecec')]},
        {'selector': 'thead tr', 'props': [('height', '40px')]},
        {'selector': 'tbody tr', 'props': [('height', '22px')]},
        {'selector': 'tbody tr:nth-child({})'.format(num_last_row), 'props': [('font-weight', 'bold'),
                                                                              ('background', '#e0dcdc')]},
        {'selector': 'tbody td', 'props': [('width', '100px')]}
    ]
    columns_width = [
        {'selector': 'tbody td:nth-child(1)', 'props': [('width', '25px')]},
        {'selector': 'tbody td:nth-child(2)', 'props': [('width', '150px')]},
    ]
    styles = [
        *table_style,
        *columns_width
    ]
    return styles


with open('table_canerr_new.html', 'w') as file:
    # запись первой части таблицы
    file.write(html_string.format(
        table=data1.style.applymap(highlight_not_zero, subset=(np.arange(0, (len(data1) - 1)), data1.columns))
        .set_table_styles(table_styles(len(data1)))
        .hide(axis='index')
        .to_html()))
    # запись пробела
    if len(data2) > 1:
        file.write('<div style="height:22px; width:100%; clear:both;"></div>')
        file.write(html_string.format(
            table=data2.style.applymap(highlight_not_zero, subset=(np.arange(0, (len(data2) - 1)), data2.columns))
            .set_table_styles(table_styles(len(data2)))
            .hide(axis='index')
            .to_html()))
    else:
        print('No manual data')

import pdfkit

options = {
    'page-size': 'A4',
    'orientation': 'landscape',
    'margin-left': '35mm',
    'margin-top': '50mm'
}
pdfkit.from_file('table_canerr_new.html', '/Users/user/Downloads/{}.pdf'.format(prev_filename), options=options)
