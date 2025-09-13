oper_am = ["'mod1'", "'mod2'", "'mod3'", "'mod4'", "'mod5'",
           "'mod7'", "'mod8'", "'mod9'", "'mod11'", "'mod12'",
           "'mod13'", "'mod14'", "'mod15'", "'mod16'", "'mod17'",
           "'mod18'", "'mod19'", "'mod20'", "'mod21'", "'mod22'",
           "'mod24'", "'mod25'",
           ]

# Добавляю операции c ' stv'
oper_am_stv = [f"{mod[:-1]} stv'" for mod in oper_am]
oper_auto_manual = [item for pair in zip(oper_am, oper_am_stv) for item in pair]

oper_custom_mmops = ["'mmops'", "'custom'"]
oper_sla_names = ["Ops exceed", "Add req", "RF Error", "Orch Lag", "Total"]

chat_names_dict = {
    'stv': ['stv-auto-transfers', 'stv-external-transfers', 'stv-mod-19'],
    'all': ['auto-transfers-cfs', 'auto-transfers-cfs-mod19', 'mmops']
}
chat_name_stv = chat_names_dict['stv']
chat_name_all = chat_names_dict['stv'] + chat_names_dict['all']

# Все операции в стевия - A-M, будут как 2 минуты
# dict_transf_sla_stv = {mod: 60 for mod in oper_am_stv}
dict_transf_sla_stv = {
    "'mod1 stv'": 60,
"'mod2 stv'": 60,
"'mod3 stv'": 60,
"'mod4 stv'": 60,
"'mod5 stv'": 60,
"'mod7 stv'": 60,
"'mod8 stv'": 60,
"'mod9 stv'": 60,
    "'mod11 stv'": 240,
    "'mod12 stv'": 240,
    "'mod13 stv'": 60,
    "'mod14 stv'": 240,
    "'mod15 stv'": 240,
    "'mod16 stv'": 60,
    "'mod17 stv'": 240,
    "'mod18 stv'": 60,
    "'mod19 stv'": 240,
    "'mod20 stv'": 240,
    "'mod21 stv'": 240,
"'mod22 stv'": 60,
    "'mod24 stv'": 240,
    "'mod25 stv'": 240
}
# сла мануальных операций, для авто-мануал +1 минута в проверке выхода
dict_transf_sla = dict_transf_sla_stv | {
                      "'mod1'": 240,
                      "'mod2'": 480,
                      "'mod3'": 300,
                      "'mod4'": 180,
                      "'mod5'": 180,
                      "'mod7'": 480,
                      "'mod8'": 480,
                      "'mod9'": 480,
                      "'mod11'": 480,
                      "'mod12'": 180,
                      "'mod13'": 240,
                      "'mod14'": 480,
                      "'mod15'": 480,
                      "'mod16'": 240,
                      "'mod17'": 480,
                      "'mod18'": 180,
                      "'mod19'": 480,
                      "'mod20'": 480,
                      "'mod21'": 480,
                      "'mod22'": 480,
                      "'mod24'": 480,
                      "'mod25'": 480,
                      # время ммопс и кастом специально больше на минуту, потому что это мануал
                      # для авто-мануал время больше на 2 мин, для мануал на 1
                      # здесь уже учтено +1
                      "'mmops'": 900,
                      "'custom'": 480
}

# Поинты всех auto = 0
dict_transf_point_auto = {(mod.replace("'", "") + '-a'): 0 for mod in oper_auto_manual}
# Поинты обычных auto-manual
dict_transf_point_auto_manual = {
    "mod1-am": 4,
    "mod2-am": 8,
    "mod3-am": 5,
    "mod4-am": 3,
    "mod5-am": 3,
    "mod7-am": 8,
    "mod8-am": 8,
    "mod9-am": 8,
    "mod11-am": 8,
    "mod12-am": 3,
    "mod13-am": 4,
    "mod14-am": 8,
    "mod15-am": 8,
    "mod16-am": 4,
    "mod17-am": 8,
    "mod18-am": 3,
    "mod19-am": 8,
    "mod20-am": 8,
    "mod21-am": 8,
    "mod22-am": 8,
    "mod24-am": 8,
    "mod25-am": 8
}
# Поинты custom + mmops
dict_transf_point_cus_mmo = {
    "custom-m": 7,
    "mmops-a": 1,
    "mmops-m": 14,
}

# Поинты обычных manual = Поинты обычных auto-manual - 1
dict_transf_point_manual = {key.replace('-am', '-m'): value - 1
                            for key, value in dict_transf_point_auto_manual.items()}

# Поинт auto-manual в stv = 2
# dict_transf_point_auto_manual_stv = {key.replace('-am', ' stv-am'): 2 for key, value in
#                                      dict_transf_point_auto_manual.items()}
dict_transf_point_auto_manual_stv = {
    "mod1 stv-am": 2,
    # "mod2 stv-am": 8,
    # "mod3 stv-am": 5,
    # "mod4 stv-am": 3,
    # "mod5 stv-am": 3,
    # "mod7 stv-am": 8,
    # "mod8 stv-am": 8,
    # "mod9 stv-am": 8,
    "mod11 stv-am": 5,
    "mod12 stv-am": 5,
    "mod13 stv-am": 2,
    "mod14 stv-am": 5,
    "mod15 stv-am": 5,
    "mod16 stv-am": 2,
    "mod17 stv-am": 5,
    "mod18 stv-am": 2,
    "mod19 stv-am": 5,
    "mod20 stv-am": 5,
    "mod21 stv-am": 5,
    # "mod22 stv-am": 8,
    "mod24 stv-am": 5,
    "mod25 stv-am": 5
}



# Поинт manual в stv = 1 (manual в stv нет)
dict_transf_point_manual_stv = {key.replace('-am', '-m'): value - 1
                                for key, value in dict_transf_point_auto_manual_stv.items()}

# Объединение всех
dict_transf_point = (dict_transf_point_auto | dict_transf_point_auto_manual | dict_transf_point_manual |
                     dict_transf_point_cus_mmo |
                     dict_transf_point_auto_manual_stv | dict_transf_point_manual_stv)
