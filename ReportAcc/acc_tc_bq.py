import pandas as pd
import os
import settings
from ReportTransf import operations_tr


def tc_rows(sla_tc, sla_tc_sum, grand_tot_tc, transf_filename):
    path = settings.path_transf
    oper_am = operations_tr.oper_auto_manual
    oper_cusmmo = operations_tr.oper_custom_mmops
    skip_to_grand = len(oper_am) * 2 + 2 + len(oper_cusmmo) + 2 + 1
    skip_to_sla = skip_to_grand + 9
    check_file = os.path.isfile(path + transf_filename)
    if not check_file:
        print('Перед сборкой аккаунтов нужно собрать отчет трансферов - {}'.format(path + transf_filename))
    data_grand_total = pd.read_csv(path + transf_filename, header=0, skiprows=skip_to_grand, nrows=7)
    data_sla = pd.read_csv(path + transf_filename, header=0, skiprows=skip_to_sla)

    print(data_grand_total)

    # Заменяю Oper на Req, чтобы в первом столбце показывать кол-во реквестов
    data_grand_total['Oper'] = data_grand_total['Req']
    data_grand_total = data_grand_total.drop('Req', axis=1)
    rows_tc_tr = data_grand_total.values.tolist()
    rows_tc_tr[6][7] = round(float(rows_tc_tr[6][7].partition('%')[0])/100, 3)

    succ_transf_sum = data_grand_total['Suc'][len(data_grand_total)-1] - data_grand_total['Suc'][0]
    sla_transf = {}
    for i in range(0, len(data_sla)):
        key = data_sla['False SLA'][i]
        value = data_sla['Oper'][i]
        sla_transf[key] = value

    all_sum = sla_tc_sum + succ_transf_sum

    res_sla_tc = {
        'Ops exceed': {'op': sla_transf['Ops exceed'] + sla_tc},
        'Add req': {'op': sla_transf['Add req'] + 0},
        'RF Error': {'op': sla_transf['RF Error'] + 0},
        'Orch Lag': {'op': sla_transf['Orch Lag'] + 0}
    }
    for key in res_sla_tc:
        res_sla_tc[key]['proc'] = round(res_sla_tc[key]['op'] / all_sum, 3)
    proc_by_ops = round(res_sla_tc['Ops exceed']['proc'] * 100, 1)
    sum_op_tc = sum(res_sla_tc[key]['op'] for key in res_sla_tc)
    sum_proc_tc = sum(res_sla_tc[key]['proc'] for key in res_sla_tc)

    rows_tc_sla = [
        [key, '', '', '', '', '', res_sla_tc[key]['op'], res_sla_tc[key]['proc']] for key in res_sla_tc
    ]
    rows_tc_sla += [['Total', '', '', '', '', '', sum_op_tc, sum_proc_tc]]

    transf_tc_grand = rows_tc_tr[6].copy()
    transf_tc_grand.pop(0)
    transf_tc_grand[6] = round(int(transf_tc_grand[5]) / all_sum, 3)
    grand_tot_tc[6] = round(int(grand_tot_tc[5]) / all_sum, 3)
    if (transf_tc_grand[6] + grand_tot_tc[6]) > sum_proc_tc:
        grand_tot_tc[6] = sum_proc_tc - transf_tc_grand[6]
    total_list = [str(round(float(x) + float(y), 3)) for x, y in zip(grand_tot_tc, transf_tc_grand)]
    total_list[6] = str(round(sum_proc_tc * 100, 1)) + '%' + ' ({}% by ops)'.format(proc_by_ops)

    rows_tc_grand = [
        ['Account'] + grand_tot_tc,
        ['Transfers'] + transf_tc_grand,
        ['Total'] + total_list
    ]
    return rows_tc_tr, rows_tc_sla, rows_tc_grand


def bq_rows(sla_bq, sla_bq_sum, grand_tot_bq):
    all_sum = sla_bq_sum
    res_sla_bq = {
        'Ops exceed': {'op': sla_bq},
        'Add req': {'op': 0},
        'RF Error': {'op': 0},
        'Orch Lag': {'op': 0}
    }
    for key in res_sla_bq:
        res_sla_bq[key]['proc'] = round(res_sla_bq[key]['op'] / all_sum, 3)

    proc_by_ops = round(res_sla_bq['Ops exceed']['proc'] * 100, 1)
    sum_op_bq = sum(res_sla_bq[key]['op'] for key in res_sla_bq)
    sum_proc_bq = sum(res_sla_bq[key]['proc'] for key in res_sla_bq)

    rows_bq_sla = [
        [key, '', '', '', '', '', res_sla_bq[key]['op'], res_sla_bq[key]['proc']] for key in res_sla_bq
    ]
    rows_bq_sla += [['Total', '', '', '', '', '', sum_op_bq, sum_proc_bq]]

    grand_tot_bq[6] = round(int(grand_tot_bq[5]) / all_sum, 3)
    total_list = grand_tot_bq.copy()
    total_list[6] = str(round(sum_proc_bq * 100, 1)) + '%' + ' ({}% by ops)'.format(proc_by_ops)

    rows_bq_grand = [
        ['Account'] + grand_tot_bq,
        ['Transfers'] + [],
        ['Total'] + total_list
    ]
    return rows_bq_sla, rows_bq_grand
