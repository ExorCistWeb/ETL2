from ReportTransf import operations_tr

str_chat_name_stv = ', '.join(["'{}'".format(item) for item in operations_tr.chat_name_stv])
str_chat_name_all = ', '.join(["'{}'".format(item) for item in operations_tr.chat_name_all])
chats_filter = {
        'stv': str_chat_name_stv,
        'all': str_chat_name_all
    }


def last_reason(req_id):
    qur_reason = '''
    SELECT 
        reason 
    FROM public."HistoryReason"
    WHERE request_id = {}
    AND reason NOT IN ('Service_id_1', 'Service_id_2', 'Service_id_3', 'Additional requests',
        'Orchestrator Not Found', 'Orchestrator Not Found (Account)', 'Orchestrator Not Found (Asset)',
        'Orchestrator Not Found (Wallet)')
    ORDER BY date_requested DESC
    LIMIT 1'''.format(req_id)
    return qur_reason


def pre_last_reason(req_id):
    qur_reason = '''
    SELECT 
        reason 
    FROM public."HistoryReason"
    WHERE request_id = {}
    AND reason NOT IN ('Service_id_1', 'Service_id_2', 'Service_id_3', 'Additional requests',
        'Orchestrator Not Found', 'Orchestrator Not Found (Account)', 'Orchestrator Not Found (Asset)',
        'Orchestrator Not Found (Wallet)')
    ORDER BY date_requested DESC 
    LIMIT 1 
    OFFSET 1'''.format(req_id)
    return qur_reason


def id_query_am_auto(oper, date):
    am_auto = (''' 
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r."id" IN 
    ( SELECT DISTINCT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
        WHERE (operation = {}) AND (status != 'Manual')
        AND (public."Request".date_requested BETWEEN {} AND {})
        EXCEPT
        SELECT DISTINCT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
        WHERE (operation = {}) AND (status = 'Taken') AND (deleted = false)
        AND (public."Request".date_requested BETWEEN {} AND {})
        EXCEPT
        SELECT DISTINCT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
        WHERE (operation = {}) AND (status = 'Not done') AND (deleted = false)
        AND (public."Request".date_requested BETWEEN {} AND {})
    )
    AND hs.status = 'Done' AND hs.deleted = false
    AND r.date_requested BETWEEN {} AND {}
    '''.format(
        str_chat_name_all,
        oper, date[0], date[1], oper, date[0],
        date[1], oper, date[0], date[1], date[0],
        date[1]))
    return am_auto


def id_query_am_am(oper, date):
    am_am = ('''
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r."id" IN
    (SELECT request_id FROM public."HistoryStatus"
        LEFT JOIN public."Request"
        ON public."HistoryStatus".request_id = public."Request".id
        WHERE request_id IN (SELECT request_id FROM public."HistoryStatus" LEFT JOIN public."Request"
        ON public."HistoryStatus".request_id = public."Request".id
        WHERE (operation = {}) AND (public."Request".date_requested BETWEEN {} AND {})
        
        EXCEPT
        
        SELECT 
            request_id 
        FROM public."Request" r
        LEFT JOIN public."HistoryStatus" hs
            ON r.id = hs.request_id 
        WHERE r.operation = {} 
        AND hs.status = 'Manual' AND hs."user" IN ('bsg_transfers_BO', 'janus_bot') AND hs.deleted = false
        AND r.date_requested BETWEEN {} AND {}
        )
        AND (status = 'Taken') AND (deleted = false) AND ("user" LIKE '%Operator%')        
    )
    AND hs.status = 'Done' AND hs.deleted = false
    AND hs."user" LIKE '%Operator%'
    '''.format(str_chat_name_all,
               oper, date[0], date[1], oper,
               date[0], date[1]))
    return am_am


def id_query_am_cancel(oper, date, tr_type):
    am_cancel = (''' 
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r."id" IN    
    ( SELECT DISTINCT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id WHERE (operation = {})
        AND (public."Request".date_requested BETWEEN {} AND {})
        
        EXCEPT
        
        SELECT 
            request_id 
        FROM public."Request" r
        LEFT JOIN public."HistoryStatus" hs
            ON r.id = hs.request_id 
        WHERE r.operation = {} 
        AND hs.status = 'Manual' AND hs."user" IN ('bsg_transfers_BO', 'janus_bot') AND hs.deleted = false
        AND r.date_requested BETWEEN {} AND {}
        
        EXCEPT
        SELECT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
        WHERE (operation = {}) AND status IN ('Done', 'Skip') AND (deleted = false)
        AND (public."Request".date_requested BETWEEN {} AND {})
    ) 
    AND hs.status = 'Not done' AND hs.deleted = false
    '''
                 .format(chats_filter[tr_type],
                         oper, date[0], date[1], oper,
                         date[0], date[1], oper,
                         date[0], date[1]))
    return am_cancel


def id_query_am_error(oper, date, tr_type):
    am_error = (''' 
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r."id" IN
    (SELECT DISTINCT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id WHERE (operation = {})
        AND (public."Request".date_requested BETWEEN {} AND {})
        
        EXCEPT
        
        SELECT 
            request_id 
        FROM public."Request" r
        LEFT JOIN public."HistoryStatus" hs
            ON r.id = hs.request_id 
        WHERE r.operation = {} 
        AND hs.status = 'Manual' AND hs."user" IN ('bsg_transfers_BO', 'janus_bot') AND hs.deleted = false
        AND r.date_requested BETWEEN {} AND {}
        
        EXCEPT
        
        SELECT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id WHERE (operation = {}) 
        AND status IN ('Done', 'Skip') AND (deleted = false)
        AND (public."Request".date_requested BETWEEN {} AND {})
    )
    AND hs.status = 'Not done' AND hs.deleted = false 
    AND hs."user" LIKE '%Operator%'
    '''.format(
        chats_filter[tr_type],
        oper, date[0], date[1], oper, date[0], date[1],
        oper, date[0], date[1]))
    return am_error


# -----------------------------------------------------------------------------------------------------------------------

def id_query_m_suc(oper, date):
    m_suc = (''' 
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r."id" IN
    (SELECT 
        DISTINCT request_id 
        FROM public."Request" r
        LEFT JOIN public."HistoryStatus" hs
            ON r.id = hs.request_id 
        WHERE r.operation = {} 
        AND hs.status = 'Manual' AND hs."user" IN ('bsg_transfers_BO', 'janus_bot') AND hs.deleted = false
        AND r.date_requested BETWEEN {} AND {}
        
        EXCEPT
        
        SELECT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
        WHERE (operation = {}) AND (status = 'Not done') AND (public."HistoryStatus".deleted = false)
        AND (public."Request".date_requested BETWEEN {} AND {})
    )
    AND hs.status = 'Done' AND hs.deleted = false 
    AND r.date_requested BETWEEN {} AND {}
    '''.format(
        str_chat_name_all,
        oper, date[0], date[1], oper, date[0], date[1], date[0], date[1]))
    return m_suc


def id_query_m_cancel(oper, date, tr_type):
    m_cancel = (''' 
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r."id" IN
    (SELECT 
        DISTINCT request_id 
        FROM public."Request" r
        LEFT JOIN public."HistoryStatus" hs
            ON r.id = hs.request_id 
        WHERE r.operation = {} 
        AND hs.status = 'Manual' AND hs."user" IN ('bsg_transfers_BO', 'janus_bot') AND hs.deleted = false
        AND r.date_requested BETWEEN {} AND {}
        
        EXCEPT
        
        SELECT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
        WHERE (operation = {}) AND status IN ('Done', 'Skip') AND (public."HistoryStatus".deleted = false)
        AND (public."Request".date_requested BETWEEN {} AND {})
    )
    AND hs.status = 'Not done'
    AND hs.deleted = false
    '''.format(chats_filter[tr_type],
               oper, date[0], date[1], oper,
               date[0], date[1]))
    return m_cancel


def id_query_m_error(oper, date, tr_type):
    m_error = (''' 
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r."id" IN
    (SELECT 
        DISTINCT request_id 
        FROM public."Request" r
        LEFT JOIN public."HistoryStatus" hs
            ON r.id = hs.request_id 
        WHERE r.operation = {} 
        AND hs.status = 'Manual' AND hs."user" IN ('bsg_transfers_BO', 'janus_bot') AND hs.deleted = false
        AND r.date_requested BETWEEN {} AND {}
        
        EXCEPT
        
        SELECT request_id FROM public."Request" LEFT JOIN public."HistoryStatus"
        ON public."Request".id = public."HistoryStatus".request_id 
        WHERE (operation = {}) AND status IN ('Done', 'Skip') AND (public."HistoryStatus".deleted = false)
        AND (public."Request".date_requested BETWEEN {} AND {})
    )
    AND hs.status = 'Not done' AND hs.deleted = false
    '''.format(chats_filter[tr_type],
               oper, date[0], date[1], oper,
               date[0], date[1]))
    return m_error


# -----------------------------------------------------------------------------------------------------------------------

def id_query_cusmmo_suc(oper, date):
    cusmmo_suc = ''' 
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r.operation = {} 
    AND hs.status = 'Done' 
    AND hs."user" ilike '%operator%' AND hs.deleted = false
    AND r.date_requested BETWEEN {} AND {}'''.format(str_chat_name_all, oper, date[0], date[1])
    return cusmmo_suc


def id_query_mmops_bot(oper, date):
    mmops_bot = '''
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
        
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r.operation = {} 
    AND hs.status = 'Done'
    AND hs.deleted = false AND hs."user" = 'MMOPS_request_bot'
    AND r.date_requested BETWEEN {} AND {}
    
    EXCEPT 
    
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id        
    WHERE 1=1
    AND rs.chat_name IN ({}) 
    AND r.operation = {}
    AND hs.status = 'Done'
    AND hs.deleted = false
    AND hs."user" ilike '%operator%'
    AND r.date_requested BETWEEN {} AND {}
    '''.format(str_chat_name_all, oper, date[0], date[1],
               str_chat_name_all, oper, date[0], date[1])
    return mmops_bot


def id_query_cusmmo_not_done(oper, date, tr_type):
    cusmmo_not_done = ''' 
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
        
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r.operation = {}
    AND hs.deleted = 'false' AND hs.status = 'Not done' AND hs.status != 'Skip'
    AND hs."user" ilike '%operator%'
    AND r.date_requested BETWEEN {} AND {}
       
    EXCEPT
   
    SELECT
        DISTINCT r."id"
    FROM public."Request" r
    LEFT JOIN public."RequestSlack" rs
        ON rs.request_id = r."id"
    LEFT JOIN public."HistoryStatus" hs
        ON hs.request_id = r.id
    WHERE 1=1
    AND rs.chat_name IN ({})
    AND r.operation = {} 
    AND hs.status = 'Done' AND hs.deleted = 'false' 
    AND r.date_requested BETWEEN {} AND {}
    '''.format(
        chats_filter[tr_type], oper, date[0], date[1],
        chats_filter[tr_type], oper, date[0], date[1])
    return cusmmo_not_done
