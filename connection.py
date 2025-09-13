import psycopg2


def conn_local_tc():
    conn_param = psycopg2.connect(
        database="radzha02_09_25", user='user', password='0000',
        host='localhost', port='5432')
    return conn_param


def conn_vm_tc():
    conn_param = psycopg2.connect(
        database="radzha", user='defaultuser',
        host='000', port='000'.format(),
        sslmode='require',
        sslcert='/Users/user/database_certs/tc_bq/defaultuser.crt',
        sslkey='/Users/user/database_certs/tc_bq/defaultuser.key')
    return conn_param


def cred(param):
    if param == 'vm-tc':
        return conn_vm_tc()
    elif param == 'local-tc':
        return conn_local_tc()
    else:
        return 'parameter is incorrect'
