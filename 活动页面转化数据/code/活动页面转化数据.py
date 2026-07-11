import os
import sys
import threading
import time

import pandas as pd
import numpy as np
import warnings
import re
import datetime
from sqlalchemy import create_engine
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')
qf = qfsql()


class DataLoader():
    def get_time(self):
        time_now = datetime.datetime.now()
        time_yesterday = time_now - datetime.timedelta(1)
        month = time_yesterday.month
        if month < 10:
            month = '0' + str(month)
        else:
            month = month
        time_yesterday = time_yesterday.strftime('%Y-%m-%d')
        return time_yesterday, month

    def activity_visit(self, start_time, end_time, activity_id, month):
        sql_activity_visit = f'''
           select count(page_name) as 'pv',count(distinct phone_num) as 'uv' from mz_event_front_report_2022{month} where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'
           and page_name in ('MYCustomActivityVC','active','active.ActiveActivity')
           and phone_num!=0
           and params like '%"id":"{activity_id}"%'
           '''
        print(f'{activity_id}活动页uv done')
        return qf.data_fetcher_maidian(sql_activity_visit)

    def order_buy(self, start_time, end_time):
        sql_order_use = f'''
        select
       mo.member_id,
       mo.order_no,
       mm.mobile,
       modp.spu_no,
       modp.original_price*modp.quantity as 'original_price',
       modp.amount,
       modp.quantity
        from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no
        left join mz_member mm on mm.id=mo.member_id
        where date(mo.created_at) between '{start_time}' and '{end_time}'
        '''
        return qf.data_fetcher_xiaochengxu(sql_order_use)

    # 正则匹配数据 获取不同模式下的spu_no
    def get_data_re(self, df1, params='spu_no', num=1):
        if num == 1:
            # 商详页面上个活动页的id正则匹配。
            df1[params] = df1['params'].map(lambda x: re.findall('.*?"params":{"id":"(.*?)".*?', x))
        elif num == 2:
            ## 进行商品id spu_no正则匹配
            df2 = df1.copy()
            df2[params] = df1['params'].map(lambda x: re.findall('.*?"id":"(.*?)","is_seckill".*?', x))
            df2 = df2[df2[params].map(lambda x: len(x) > 0)]
            df2[params] = df2[params].map(lambda x: x[0])
            df1[params] = df1['params'].map(lambda x: re.findall('.*?spu_no":"(.*?)".*?', x))
            df1 = df1[df1[params].map(lambda x: len(x) > 0)]
            df1[params] = df1[params].map(lambda x: x[0])
            return df2.append(df1, ignore_index=True)
        else:
            # 其他字段的正则匹配。
            df1[params] = df1['params'].map(lambda x: re.findall(f'.*?{params}":"(.*?)".*?', x))
        df2 = df1[df1[params].map(lambda x: len(x) > 0)]
        df2[params] = df2[params].map(lambda x: x[0])
        return df2


def goods_detail(start_time, end_time, month):
    sql_goods_detail = f'''
    select
   phone_num,
   page_name,
   event_id,
   params,
   from_unixtime(timestamp)
    from mz_event_front_report_2022{month}
    where date(created_at) between '{start_time}' and '{end_time}'
    and page_name in ('goodsDetail','GgGoodsInfoVC','goods_detail.GoodsDetailScrollActivity','goods_detail')
    and params regexp 'page_name":"active|page_name":"active.ActiveActivity|page_name":"MYCustomActivityVC'
    '''
    print('goods_detail done')
    return qf.data_fetcher_maidian(sql_goods_detail)


def clearn_data(start_time, end_time, activity_id, month, goods_detail=pd.DataFrame()):
    data_loader = DataLoader()
    data_goods_detail = goods_detail.copy()
    data_activity_visit = data_loader.activity_visit(start_time, end_time, activity_id, month)
    data_order_buy = data_loader.order_buy(start_time, end_time)
    # data_goods_detail=data_loader.goods_detail(start_time,end_time,month)
    data_goods_detail = data_loader.get_data_re(data_goods_detail, params='id', num=1)
    data_goods_detail = data_loader.get_data_re(data_goods_detail, params='spu_no', num=2)
    data_goods_detail = data_goods_detail[data_goods_detail['id'] == activity_id]
    data_order_buy.rename(columns={'mobile': 'phone_num'}, inplace=True)
    data_activity_conversion = pd.merge(data_goods_detail, data_order_buy, on=['phone_num', 'spu_no'], how='inner')
    data_activity_visit['order_count'] = len(data_activity_conversion['order_no'].unique())
    data_activity_visit['order_member'] = len(data_activity_conversion['phone_num'].unique())
    data_activity_visit['original_price'] = data_activity_conversion['original_price'].sum()
    data_activity_visit['amount'] = data_activity_conversion['amount'].sum()
    data_activity_visit['quantity'] = data_activity_conversion['quantity'].sum()
    data_activity_visit['activity_id'] = activity_id
    data_activity_visit['created_at'] = start_time
    return data_activity_visit[
        ['activity_id', 'pv', 'uv', 'order_count', 'order_member', 'original_price', 'amount', 'quantity',
         'created_at']]


if __name__ == '__main__':
    time_start = time.time()
    start_time = '2022-10-31'
    end_time = start_time
    month = '10'
    data_goods_detail = goods_detail(start_time, end_time, month)
    data1 = clearn_data(start_time, end_time, '3222', month, data_goods_detail)
    data2 = clearn_data(start_time, end_time, '3223', month, data_goods_detail)
    data3 = clearn_data(start_time, end_time, '3224', month, data_goods_detail)
    data4 = clearn_data(start_time, end_time, '3225', month, data_goods_detail)
    data5 = clearn_data(start_time, end_time, '3226', month, data_goods_detail)
    data6 = clearn_data(start_time, end_time, '3227', month, data_goods_detail)
    data7 = clearn_data(start_time, end_time, '3228', month, data_goods_detail)
    data8 = clearn_data(start_time, end_time, '3229', month, data_goods_detail)
    data9 = clearn_data(start_time, end_time, '3230', month, data_goods_detail)
    data10 = clearn_data(start_time, end_time, '3231', month, data_goods_detail)
    df = data1.append([data2, data3, data4, data5, data6, data7, data8, data7, data9, data10])
    conn = create_engine(
        'mysql+pymysql://mlh_analyse:s7l7jqX9MT6F9ROpwQyOIDn0YvbZQnPB@172.29.105.44:3306/mlh_?charset=utf8')
    df.to_sql('activity_conversion_data', con=conn, if_exists='append', index=False)
    print(df)
    time_end = time.time()
    # 计算程序执行所需时间
    print("程序运行时间：%.2f s" % (time_end - time_start))
    print('done')
