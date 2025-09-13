tc_group = ["Benjamin", "Hanna", "Sam", "Merab", "Vincent", "Wiener Hoffmann", "Greta Weber", "Eduard Mann",
            "Max", "Andrew B.", "Karsten", "Stanford Stone", "Max Frisby", "Paline", "Griefer Otto"]

operator_text = ("AND ((requester_name LIKE '%Operator%') OR " +
                 " OR ".join(f"(requester_name LIKE '%{name}%')" for name in tc_group) + ")")

requester_text = ("AND ((requester_name NOT LIKE '%Operator%') AND " +
                  " AND ".join(f"(requester_name NOT LIKE '%{name}%')" for name in tc_group) + ")")


def query_account(oper, chat, date):
    query = ''' SELECT COUNT(DISTINCT public."Request".id), SUM(number_of_operations_done) FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done is not null)
    AND (public."Request".date_requested BETWEEN {} AND {})
EXCEPT
SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."Request".id = public."HistoryStatus".request_id
    WHERE (operation = {}) AND status = 'Not done' AND (deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, date[0], date[1],
                                                                        oper, date[0], date[1], date[0], date[1])
    return query


def id_query_account(oper, chat, date):
    id_query = ''' SELECT DISTINCT public."Request".id FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done is not null)
    AND (public."Request".date_requested BETWEEN {} AND {})
EXCEPT
SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."Request".id = public."HistoryStatus".request_id
    WHERE (operation = {}) AND status = 'Not done' AND (deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, date[0], date[1],
                                                                        oper, date[0], date[1], date[0], date[1])
    return id_query


def query_account_orchestator(oper, chat, date):
    query = ''' SELECT COUNT(DISTINCT public."Request".id) FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done is null)
    AND (public."Request".date_requested BETWEEN {} AND {})
EXCEPT
SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."Request".id = public."HistoryStatus".request_id
    WHERE (operation = {}) AND status = 'Not done' AND (deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, date[0], date[1],
                                                                        oper, date[0], date[1], date[0], date[1])
    return query


def id_query_account_orchestator(oper, chat, date):
    query = ''' SELECT DISTINCT public."Request".id FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done is null)
    AND (public."Request".date_requested BETWEEN {} AND {})
EXCEPT
SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."Request".id = public."HistoryStatus".request_id
    WHERE (operation = {}) AND status = 'Not done' AND (deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, date[0], date[1],
                                                                        oper, date[0], date[1], date[0], date[1])
    return query


def query_account_operator(oper, chat, date):
    query_with_operator = ''' SELECT COUNT(DISTINCT public."Request".id), SUM(number_of_operations_done) FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done is not null)
    {}
    AND (public."Request".date_requested BETWEEN {} AND {})
EXCEPT
SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."Request".id = public."HistoryStatus".request_id
    WHERE (operation = {}) AND status = 'Not done' AND (deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, operator_text,
                                                                        date[0], date[1], oper, date[0],
                                                                        date[1], date[0], date[1])
    return query_with_operator


def id_query_account_operator(oper, chat, date):
    id_query_with_operator = ''' SELECT DISTINCT public."Request".id FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done is not null)
    {}
    AND (public."Request".date_requested BETWEEN {} AND {})
EXCEPT
SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."Request".id = public."HistoryStatus".request_id
    WHERE (operation = {}) AND status = 'Not done' AND (deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, operator_text,
                                                                        date[0], date[1], oper, date[0],
                                                                        date[1], date[0], date[1])
    return id_query_with_operator


def query_account_requester(oper, chat, date):
    query_requester = ''' SELECT COUNT(DISTINCT public."Request".id), SUM(number_of_operations_done) FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done is not null)
    {}
    AND (public."Request".date_requested BETWEEN {} AND {})
EXCEPT
SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."Request".id = public."HistoryStatus".request_id
    WHERE (operation = {}) AND status = 'Not done' AND (deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, requester_text,
                                                                        date[0], date[1], oper, date[0],
                                                                        date[1], date[0], date[1])
    return query_requester


def id_query_account_requester(oper, chat, date):
    id_query_requester = ''' SELECT DISTINCT public."Request".id FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done is not null)
    {}
    AND (public."Request".date_requested BETWEEN {} AND {})
EXCEPT
SELECT DISTINCT public."Request".id FROM public."Request"
LEFT JOIN public."HistoryStatus"
    ON public."Request".id = public."HistoryStatus".request_id
    WHERE (operation = {}) AND status = 'Not done' AND (deleted = false)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, requester_text,
                                                                        date[0], date[1], oper, date[0],
                                                                        date[1], date[0], date[1])
    return id_query_requester


def query_account_done0(oper, chat, date):
    query = ''' SELECT COUNT(DISTINCT public."Request".id) FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done = 0)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, date[0], date[1])
    return query


def id_query_account_done0(oper, chat, date):
    query = ''' SELECT DISTINCT public."Request".id FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done = 0)
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, date[0], date[1])
    return query


def query_account_operator_done0(oper, chat, date):
    query_with_operator = ''' SELECT COUNT(DISTINCT public."Request".id) FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done = 0)
    {}
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, operator_text,
                                                                        date[0], date[1], date[0], date[1])
    return query_with_operator


def id_query_account_operator_done0(oper, chat, date):
    query_with_operator = ''' SELECT DISTINCT public."Request".id FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done = 0)
    {}
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, operator_text,
                                                                        date[0], date[1], date[0], date[1])
    return query_with_operator


def query_account_requester_done0(oper, chat, date):
    query_requester = ''' SELECT COUNT(DISTINCT public."Request".id) FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done = 0)
    {}
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, requester_text,
                                                                        date[0], date[1], date[0], date[1])
    return query_requester


def id_query_account_requester_done0(oper, chat, date):
    query_requester = ''' SELECT DISTINCT public."Request".id FROM public."Request"
WHERE "id" IN(
SELECT DISTINCT public."Request".id FROM public."RequestSlack"
 LEFT JOIN public."Request"
    ON public."RequestSlack".request_id = public."Request".id
    WHERE (operation = {}) AND (chat_name = {}) AND (number_of_operations_done = 0)
    {}
    AND (public."Request".date_requested BETWEEN {} AND {})) '''.format(oper, chat, requester_text,
                                                                        date[0], date[1], date[0], date[1])
    return query_requester
