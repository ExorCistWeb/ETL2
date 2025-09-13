import re


def mmops_label_from_text(text: str):
    """
    Функция распознает Label и Amount из mmops запросов
    :param text: - необработанный текст запроса, т.к. в mmops 1 реквест = 1 перевод
    :return label: - название монеты
    :return amount: - кол-во
    """
    text = text.replace('<@U0185J14FPT>', '')
    text = text.replace('<tel:', '')
    urgent_word = re.search(r'(?i)urgent', text)
    if urgent_word:
        text = text.replace(urgent_word[0], '')

    brackets = re.search(r'[\(\[].*?[\)\]]', text)
    if brackets:
        text = text.replace(brackets[0], '')

    number_k = re.search(r'\b\d+(\s*?k){1,5}\b', text)
    if number_k:
        text = text.replace(number_k[0], '')

    # label = буквы и цифры
    label_0 = re.search(r'([A-Za-z]+\d+|\d+[A-Za-z]+)', text)
    if label_0:
        label = label_0[0]
    else:
        # label = только буквы
        label_1 = re.search(r'([A-Za-z]+)', text)
        label = label_1[0] if label_1 else ''

    text = text.replace(label, '')
    text = text.replace(' ', '')
    amount_0 = re.search(r'(\d*\.)?\d+', text)
    if amount_0:
        amount = float(amount_0[0])
    else:
        if number_k:
            amount = float(number_k[0].replace('k', '000'))
        else:
            amount = 0
    return label, amount


def transfers_label_from_text(request_id, text: str):
    """
    Функция распознает Label и Amount, Alias from и Alias to из всех трансферов
    Внутри текста может быть более 1 трансфера, поэтому функция возвращает список
    :param request_id:
    :param text: - необработанный текст запроса (
    :return: - Список в формате [request_id, label, amount, alias_from, alias_to]
    """
    split_original = 'View original message'
    split_manual = 'Manual:comrade: button'
    if split_original in text:
        text = text.split(split_original)[1]
    if split_manual in text:
        text = text.split('Manual:comrade: button')[0]
    text_list = text.split('\n')
    result_items = []
    for item in text_list:
        if 'send' in item or 'move' in item:
            # Mode
            mode = 'automate' if 'automate' in item else 'manual'
            # Label + Amount
            label_amount = re.findall(
                r'[send|move]\s*["|*|\"]?\s*[`|*]?([\d{1,15}|\.|\,]+|all|&lt;all&gt;|&lt;all amount&gt;|ALL|the same amount|same amount|&lt;same amount&gt;|&lt;the same amount&gt;|&lt;total amount&gt;|&lt;same amount&gt;|<total amount>)\s*[*|>]?\s*[*|(]?([0-9A-Za-z]+)',
                item
            )
            if label_amount:
                amount = label_amount[0][0].replace(',', '.')
                label = label_amount[0][1]
                if label.isdigit() or 'amount' in label or 'same' in label \
                        or label == 'the' or label == 'from' or label == 'all':
                    label = ''
                # Проверка amount на float
                try:
                    float(amount)
                except ValueError:
                    amount = None
            else:
                amount, label = None, ''
            # Alias from + to
            alias_from_0 = re.findall(r'from\s*[`|"|\"]?[A-Za-z0-9]+', item)
            if alias_from_0:
                alias_from = alias_from_0[0]
                alias_from = alias_from.replace('from', '').replace(' ', '').replace('`', '').replace('"', '')
            else:
                alias_from = ''
            alias_to_0 = re.findall(r'to\s*[`|"|\"]?[A-Za-z0-9]+', item)
            if alias_to_0:
                alias_to = alias_to_0[0]
                alias_to = alias_to.replace('to', '').replace(' ', '').replace('`', '').replace('"', '')
            else:
                alias_to = ''
            # Wallet from + to
            w_from = re.findall(r'from\s*[`|"|\"]?.*?wallet\s*(.*?)\s*\)', item)
            wallet_from = w_from[0] if w_from else ''
            w_to = re.findall(r'to\s*[`|"|\"]?.*?wallet\s*(.*?)\s*\)', item)
            wallet_to = w_to[0] if w_to else ''
            # Network
            network_0 = re.findall(r'on\s*network\s*(.+)', item)
            network = network_0[0].split()[0].split(':')[0] if network_0 else ''
            # Stock + chain
            stock_from = case_stock(alias_from)
            stock_to = case_stock(alias_to)
            if stock_from == '' or stock_to == '':
                chain = 'unidentified'
            elif stock_from == stock_to:
                chain = 'offchain'
            else:
                chain = 'onchain'
            result_items += [
                [request_id, label, amount, alias_from, alias_to,
                 wallet_from, wallet_to, network,
                 stock_from, stock_to, chain]
            ]
    return result_items


def case_stock(alias):
    dict_stock = {
        'bybit': ['bbbq'],
        'bitcoin': ['bcomzz'],
        'bitfinex': ['bfbq', 'bfbqpr', 'bfbqtest'],
        'binance': ['binbq', 'orderly001'],
        'bequant': ['bqbq', 'beq'],
        'bequant europe': ['bqebq', 'bqxbq'],
        'bitstamp': ['bsbq'],
        'bittrex': ['btrbq'],
        'bitget': ['btgbqpr'],
        'bitmart': ['bitbq'],
        'coinbase': ['cbalb'],
        'changelly': ['chbq'],
        'crosstower': ['ctalb', 'ctgalb'],
        'crypto': ['crbq'],
        'deribit': ['derbq', 'derbq02', 'derbq03', 'derbqks'],
        'dsx': ['dsxbq'],
        'fireblocks': ['fbbqpr'],
        'ftx': ['ftxbq'],
        'huobi': ['huobq', 'huobqpr'],
        'kraken': ['kralb', 'krbq', 'krc'],
        'kucoin': ['kucbq', 'kucbqpr'],
        'okx': ['okbqpr', 'okb', 'okebq'],
        'poloniex': ['polbq', 'pln'],
        'puma': ['puma'],
        'tradefada': ['trfdbq'],
        'xgo': ['xgobqpr', 'xgo'],
        'hit': ['hitalb', 'zzm', 'hitzz', 'hit'],
        'gate': ['gat', 'GATbqpr'],
        'mexc': ['mexc', 'MEX'],
        'matrixport': ['mtx'],
        'whitebit': ['wbbqpr'],
        'woox': ['wxbq']
    }
    for stock, substrings in dict_stock.items():
        for sub in substrings:
            if sub.lower() in alias.lower():
                return stock
    return ''
