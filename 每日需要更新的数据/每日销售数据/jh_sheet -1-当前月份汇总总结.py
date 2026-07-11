# -*- coding: utf-8 -*-
import time

import pandas as pd
import pymysql
import warnings
import threading
import datetime

warnings.filterwarnings('ignore')


# hmm = '''茂美：172.29.105.152  all_read  fda782eab1245981cf680e3708812e6c '''
# aaa = '''茂乐惠H5：       172.29.105.150 all_read       端口：3006           333109eb4fed6ae40018bd154581f4a2'''
def data_fetcher(stmt, con_type=1):
    '''
    con_type (int) default 1
    1 = 小程序
    2 = h5
    3 = CRM
    '''
    try:
        if con_type == 1:
            con = pymysql.connect(host='172.29.105.158',
                                  port=3306,
                                  user='makeup_analyze',
                                  password='fda782eab1245981cf680e3708812e6c',
                                  database='mlh_core', charset='utf8')
            # con = pymysql.connect(host='172.29.105.150',
            #                     port=3306,
            #                    user='makeup_read',
            #                   password='BSexM3iTqL5JBTMXEUttk8rI5LJECo4n',
            #                  database='mlh_core', charset='utf8')
        elif con_type == 2:
            con = pymysql.connect(host='172.29.105.143',
                                  port=3306,
                                  user='mlh_read',
                                  password='5pw7t5pd1qxtloix3wps7h4nrcthgkfr',
                                  database='maolehui',
                                  charset='utf8')
        #     con = pymysql.connect(host='172.29.105.150',
        #                           port=3306,
        #                           user='all_read',
        #                           password='333109eb4fed6ae40018bd154581f4a2',
        #                           database='maolehui',
        #                           charset='utf8')
        elif con_type == 3:
            con = pymysql.connect(host='172.29.105.109',
                                  port=3306,
                                  user='crm_read',
                                  password='M7HnLmXp4vE8InQr7x3tCyGv3q3sC6rGgM3nFiEc0zMcP9yJcX7sVwCjM8ChEp8t',
                                  database='myh_core', charset='utf8')
        else:
            print('Please type in the right connection type(1,2,3)!')
            return None
        data = pd.read_sql(stmt, con)
        # data = data.drop_duplicates()
        con.close()
        return data
    except Exception as e:
        print('Error: {}'.format(e))


def get_date(z, x, y):
    h5_stmt = f'''
    SELECT mo.sap_shop_id org_code, ms.name, SUM(mop.old_price * mop.quantity) ori_price1,
    SUM(mop.amount) tt_amt1, COUNT(distinct mo.out_trade_no) order_cnt1
    FROM mao_order mo 
    INNER JOIN mao_order_product mop 
    ON mo.id = mop.order_id 
    INNER JOIN mao_shop ms 
    ON mo.shop_id = ms.id 
    WHERE mop.cat_id IN 
    (SELECT distinct mpc1.id
    FROM mao_product_category mpc1 
    LEFT JOIN mao_product_category mpc2 
    ON mpc1.pid = mpc2.id 
    LEFT JOIN mao_product_category mpc3 
    ON mpc2.pid = mpc3.id 
    WHERE mpc3.id = 213
    )
    AND DATE(FROM_UNIXTIME(mo.paid_time)) BETWEEN '{z}-1-1' and '{z}-{x}-{y}'
    GROUP BY mo.sap_shop_id, ms.name 
    '''

    app_stmt = f'''
    SELECT modp.org_code, modp.warehouse_name, SUM(modp.original_price * modp.quantity) ori_price2,
    sum(modp.amount)  tt_amt2,	
    COUNT(distinct mo.order_no) order_cnt2
    FROM mz_order mo 
    INNER JOIN mz_order_delivery_product modp 
    ON mo.order_no = modp.order_no
    WHERE DATE(mo.paid_time) BETWEEN '{z}-1-1' and '{z}-{x}-{y}'
    and modp.amount != 0 
    GROUP BY modp.org_code, modp.warehouse_name
    '''

    h5_data = data_fetcher(h5_stmt, con_type=2)
    app_data = data_fetcher(app_stmt)

    # h5_data.to_csv('h5_data.csv')
    # app_data.to_csv('app_data.csv')

    res = pd.merge(app_data, h5_data, on='org_code', how='outer')
    clearn_date(res, z)


def clearn_date(res, z):
    res['real_org_name'] = res[['warehouse_name', 'name']].apply(lambda x: x[1] if pd.isna(x[0]) else x[0], axis=1)
    res[['tt_amt1', 'tt_amt2', 'order_cnt1', 'order_cnt2', 'ori_price1', 'ori_price2']] = res[
        ['tt_amt1', 'tt_amt2', 'order_cnt1', 'order_cnt2', 'ori_price1', 'ori_price2']].fillna(0)
    res['tt_amt'] = res['tt_amt1'] + res['tt_amt2']
    res['order_cnt'] = res['order_cnt1'] + res['order_cnt2']
    res['ori_price'] = res['ori_price1'] + res['ori_price2']

    ret = res[['org_code', 'real_org_name', 'ori_price', 'tt_amt', 'order_cnt']]

    hq = ret[ret['org_code'].isin(['1007', '1019'])]

    ret = ret[~ret['org_code'].isin(['1007', '1019'])]
    hq2 = hq[['ori_price', 'tt_amt', 'order_cnt']].sum(axis=0).values.tolist()
    hq2 = ['1007/1019', '深圳华强店'] + hq2
    ret = ret.reset_index(drop=True)
    ret.loc[ret.shape[0]] = hq2
    ret = ret.sort_values('org_code')
    rest_1 = ret.groupby('org_code').agg({'ori_price': 'sum', 'tt_amt': 'sum', 'order_cnt': 'sum'})
    rest_1.reset_index(inplace=True)
    warehouseName = pd.read_csv('./md.csv', encoding='gbk', engine='python')
    rest_2 = pd.merge(rest_1, warehouseName, left_on='org_code', right_on='门店号', how='left')
    rest_2 = rest_2[['org_code', 'warehouse_name', 'ori_price', 'tt_amt', 'order_cnt']]
    rest_2.to_csv(f'./年度汇总/{z}年累计汇总.csv')
    print(f'{z}月总计保存完成！！')


if __name__ == '__main__':
    time_start = time.time()
    x = input('月份：')
    y = input('日期：')
    # t1 = threading.Thread(target=get_date, args=('2022',x,y,))
    # t2 = threading.Thread(target=get_date, args=('2021',x,y,))
    # t1.start()
    # t2.start()
    # t1.join()
    # t2.join()
    get_date('2022', x, y)
    get_date('2021', x, y)
    time_end = time.time()
    # 计算程序执行所需时间
    print("程序运行时间：%.2f s" % (time_end - time_start))
    print(f'done 月总计2022-{x}-{y}')
