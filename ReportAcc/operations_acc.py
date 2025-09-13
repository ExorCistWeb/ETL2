from datetime import timedelta

oper1 = [
    "'R1'",
    "'R2'",
    "'R6'",
    "'R8'",
    "'R9'",
    "'R10'",
    "'R21'",
    "'Account acceptance procedure'"
]

oper2 = [
    "'Y1'",
    "'Y2'",
    "'Y4'",
    "'Y5'",
    "'Y8'",
    "'Y10'",
    "'Y13'",
    "'Y15'",
    "'Y16'",
    "'Y17'",
    "'Y18'",
    "'Y19'",
    "'Y20'",
    "'Y21'",
    "'Y22'",
    "'Y23'",
    "'Y25'",
    "'Y26'",
    "'Y27'",
    "'Y28'",
    "'Y29'",
    "'Y-RF1'",
    "'Y-RF4'",
    "'Special'",
    "'Exclusive'",
]

oper3 = [
    "'G1'",
    "'G2'",
    "'G3'",
    "'G4'",
    "'G5'",
    "'G6'",
    "'G7'",
    "'G9'",
    "'G10'",
    "'G11'",
    "'G12'",
    "'G13'",
    "'G17'",
    "'G18'",
    "'G19'",
    "'Send a letter'",
    "'Fees volumes report'",
]

oper4 = ["'Onchain confirmation'",
         "'Offchain confirmation'",
         "'Convert-to-USDT20 confirmation'"]

dict_sections = {}
dict_sections.update({item: 'Red operations' for item in oper1})
dict_sections.update({item: 'Yellow operations' for item in oper2})
dict_sections.update({item: 'Green operations' for item in oper3})
dict_sections.update({item: 'Orchestator operations' for item in oper4})

oper_without_sla = ["'Onchain confirmation'", "'Offchain confirmation'", "'Convert-to-USDT20 confirmation'",
                    "'Y8'", "'Y22'", "'Y27'", "'G9'"]

chatnames = ["'operational-sc'",  # 0
             "'operational-bq-sc'",  # 1
             "'exclusive-whitelisting-sc'",  # 2
             "'bq-wl-riga'",  # 3
             "'orchestator'",  # 4
             "'special-whitelisting-sc'",  # 5
             "'new-accounts-sc'",  # 6
             "'orchestrator-tc'",  # 7
             "'y-13'",  # 8
             "'exclusive-whitelisting-bq'",  # 9
             "'emails-sc'",  # 10
             "'new-accounts-bq-sc'",  # 11
             "'y-13-bq-sc'",  # 12
             "'fees-volumes-reporting'",  # 13
             "'y-26'",  # 14
             "'rops-tc-reports'",   # 15
             "'orchestrator-alb'"   # 16
             ]

dict_acc_point = {
    "'G1'": 10,
    "'G2'": 10,
    "'G3'": 3,
    "'G4'": 3,
    "'G5'": 3,
    "'G6'": 10,
    "'G7'": 10,
    "'G9'": 0,  # сла не считаем
    "'G10'": 5,
    "'G11'": 5,
    "'G12'": 3,
    "'G13'": 3,
    "'G17'": 10,
    "'G18'": 30,
    "'G19'": 3,
    "'Y1'": 7,
    "'Y2'": 5,
    "'Y4'": 5,
    "'Y5'": 5,
    "'Y8'": 15,  # сла не считаем, но 15 поинтов
    "'Y10'": 5,
    "'Y13'": 14,
    "'Y15'": 10,
    "'Y16'": 10,
    "'Y17'": 2,
    "'Y18'": 5,
    "'Y19'": 10,
    "'Y20'": 10,
    "'Y21'": 10,
    "'Y22'": 0,  # сла не считаем
    "'Y23'": 7,
    "'Y25'": 4,
    "'Y26'": 15,
    "'Y27'": 0,  # сла не считаем
    "'Y28'": 5,
    "'Y29'": 10,
    "'Y-RF1'": 5,
    "'Y-RF4'": 5,
    "'Special'": 7,
    "'Exclusive'": 7,
    "'R1'": 12,
    "'R2'": 30,
    "'R6'": 15,
    "'R8'": 20,
    "'R9'": 20,
    "'R10'": 12,
    "'R21'": 30,
    "'Account acceptance procedure'": 30,
    "'Send a letter'": 10,
    "'Fees volumes report'": 180,
    "'Onchain confirmation'": 0,  # сла не считаем
    "'Offchain confirmation'": 0,  # сла не считаем
    "'Convert-to-USDT20 confirmation'": 0  # сла не считаем
}

dict_acc_sla = {}
for operation in dict_acc_point:
    if operation not in oper_without_sla:
        dict_acc_sla[operation] = (dict_acc_point[operation] + 1) * 60
    else:
        dict_acc_sla[operation] = 1e5

dict_acc_names = {
    "'R1'": 'R1 - API key management',
    "'R2'": 'R2 - Sub-account creation',
    "'R6'": 'R6 - IP restrictions',
    "'R8'": 'R8 - Support account creation',
    "'R9'": 'R9 - Sub-account handover',
    "'R10'": 'R10 - API key management',
    "'R21'": 'R21 - Sub-account name change',
    "'Account acceptance procedure'": 'Account acceptance procedure',
    "'Y1'": 'Y1 - Configuring withdrawal whitelist',
    "'Y2'": 'Y2 - Remove all orders',
    "'Y4'": 'Y4 - Change leverage/risk limit',
    "'Y5'": 'Y5 - Close all positions',
    "'Y8'": 'Y8 - Screen Share',
    "'Y10'": 'Y10 - Pre-market operations',
    "'Y13'": 'Y13 - Direct transactions',
    "'Y15'": 'Y15 - Transfer between accounts',
    "'Y16'": 'Y16 - Enable/disable withdrawals',
    "'Y17'": 'Y17 - Deposit addresses generation for subs',
    "'Y18'": 'Y18 - Orders placement/cancelation',
    "'Y19'": 'Y19 - Small balances conversion',
    "'Y20'": 'Y20 - Link sharing',
    "'Y21'": 'Y21 - Special link sharing',
    "'Y22'": 'Y22 - Deposit refund',
    "'Y23'": 'Y23 - Address approval after whitelisting',
    "'Y25'": 'Y25 - Gas station address generation',
    "'Y26'": 'Y26 - Exclusive withdrawals',
    "'Y27'": 'Y27 - Enable Staking',
    "'Y28'": 'Y28 - Label Staking',
    "'Y29'": 'Y29 - IP adding for Binance Futures Rate Limit',
    "'Y-RF1'": 'Y-RF1 - Adding whitelist to RF',
    "'Y-RF4'": 'Y-RF4 - Robofruit labels matching',
    "'Special'": 'Special wl',
    "'Exclusive'": 'Exclusive wl',
    "'G1'": 'G1 - Get account data',
    "'G2'": 'G2 - Creating a ticket to platform helpdesk',
    "'G3'": 'G3 - Get deposit address',
    "'G4'": 'G4 - Transfer between special accounts',
    "'G5'": 'G5 - Transfer between sub and main',
    "'G6'": 'G6 - Get account balance overview',
    "'G7'": 'G7 - Get sub-account data',
    "'G9'": 'G9 - Verification status check',
    "'G10'": 'G10 - Withdrawal Confirmation',
    "'G11'": 'G11 - Activate futures for subs',
    "'G12'": 'G12 - USDT/USDT20 converting',
    "'G13'": 'G13 - Fireblocks gas station wallet transfer',
    "'G17'": 'G17 - Deposit acceptance',
    "'G18'": 'G18 - Sub-account activity check',
    "'G19'": 'G19 - Asset delegation / undelegation',
    "'Send a letter'": 'Send a letter',
    "'Fees volumes report'": 'Fees volumes report',
    "'Onchain confirmation'": 'Onchain confirmation',
    "'Offchain confirmation'": 'Offchain confirmation',
    "'Convert-to-USDT20 confirmation'": 'Convert-to-USDT20 confirmation'
}

dict_acc_text_sla = {}
for operation in dict_acc_point:
    if dict_acc_point[operation] == 0:
        dict_acc_text_sla[operation] = '-'
    else:
        dict_acc_text_sla[operation] = '0' + str(timedelta(minutes=dict_acc_point[operation]))[:4]
