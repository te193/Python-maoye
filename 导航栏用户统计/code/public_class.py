import os
import sys

import pandas as pd
import numpy as np
import warnings
import re
import datetime
from sqlalchemy import create_engine
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')
qf=qfsql()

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



    # 分类导航栏埋点数据
    def category_uv(self,start_time,end_time,model_id,activity_id,month):
        sql_activity_uv =f'''
        select phone_num,params from mz_event_front_report_2022{month} mefr where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'
        and event_id='click_category_entrance'
        and phone_num!=0
        # and params like '%"id":%"{model_id}"%,"index":%{activity_id}%'
        and params like '%"id":%"{model_id}"%'
        '''
        print(f'{model_id}活动页uv done')
        return qf.data_fetcher_maidian(sql_activity_uv)

    # 用户下单记录表
    def order_by(self,start_time,end_time):
        sql_order_use=f'''
        select
       mo.member_id,
       mm.mobile,
       modp.spu_no,
       modp.original_price*modp.quantity as 'original_price',
       modp.amount,
       modp.quantity
        from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no
        left join mz_member mm on mm.id=mo.member_id
        where date(mo.paid_time) between '{start_time}' and '{end_time}'
        '''
        return qf.data_fetcher_xiaochengxu(sql_order_use)

    # 获取每个导航页下面的商品spu
    def category_entrance_amount(self, activity_id, title):
        sql_entrance_amount = f'''
        select content from mz_custom_activity_module where custom_activity_id='{activity_id}'
        and title='{title}' 
        # and status=1 
        and content regexp 'spu_no'
        '''
        data_spu_1 = qf.data_fetcher_xiaochengxu(sql_entrance_amount)
        data_1 = []
        for i in data_spu_1['content'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?', x))[0]:
            data_1.append(i)
        data_2 = {'spu_no': data_1}
        return pd.DataFrame(data_2)

sec=set()
# 数据合并清洗
def clearn_data(start_time,end_time,activity_id,model_id,month,title):
    data_loader=DataLoader()
    data_category = data_loader.category_uv(start_time, end_time, activity_id, model_id, month)
    data_order_by = data_loader.order_by(start_time,end_time)
    data_skin_care = data_loader.category_entrance_amount(activity_id,title)
    data_a = pd.merge(data_category, data_order_by, left_on='phone_num', right_on='mobile', how='inner')
    # print(data_a)
    # print(data_skin_care)
    data_a = pd.merge(data_a, data_skin_care, on=['spu_no'], how='inner')
    data_a.drop_duplicates(inplace=True)
    list1=[]
    if model_id not in sec:
        #pv
        pv=len(data_category['phone_num'])
        if pv==0:
            print(f'{activity_id}--{model_id}--{title}-pv:{pv}')
            os._exit(0)
        list1.append(len(data_category['phone_num']))
        #uv
        list1.append(len(data_category['phone_num'].unique()))
        sec.add(model_id)
    else:
        list1.append(0)
        list1.append(0)
    # order_buy
    list1.append(len(data_a['phone_num'].unique()))
    # original_price
    list1.append(data_a['original_price'].sum())
    # amount
    list1.append(data_a['amount'].sum())
    # quantity
    list1.append(data_a['quantity'].sum())
    return list1


# 保存数据
def save_data():
    data_loader=DataLoader()
    start_time='2022-11-14'
    # start_time=data_loader.get_time()[0]
    end_time=start_time
    # month=data_loader.get_time()[1]
    month='11'
    print(start_time)
    dic1={}
    dic1['护肤']=clearn_data(start_time,end_time,'3015',1,month,'更多套装')
    dic1['彩妆']=clearn_data(start_time,end_time,'3075',2,month,'123')
    dic1['香氛']=clearn_data(start_time,end_time,'3060',3,month,'商品')
    dic1['男士']=clearn_data(start_time,end_time,'3175',4,month,'123')
    # dic1['男士']=list(map(lambda x,y:x+y,dic1['男士'],clearn_data(start_time,end_time,'3175',4,month,'123')))
    dic1['男士']=list(map(lambda x,y:x+y,dic1['男士'],clearn_data(start_time,end_time,'3175',4,month,'11')))
    dic1['洗护']=clearn_data(start_time,end_time,'3196',5,month,'17')
    # dic1['洗护']=clearn_data(start_time,end_time,'1613',5,month,'洗护')
    # dic1['洗护'] = list(map(lambda x, y: x + y, dic1['洗护'], clearn_data(start_time, end_time, '1613', 5, month, '6月洗护')))
    dic1['人气美妆']=clearn_data(start_time,end_time,'2701',6,month,'13')
    data_1=pd.DataFrame(dic1,index=['pv','uv','order_buy','original_price','amount','quantity']).T
    data_1['time']=start_time
    return data_1


if __name__ == '__main__':
    data_a=save_data()
    data_a.reset_index(inplace=True)
    data_a.rename(columns={'index':'category'},inplace=True)
    conn = create_engine('mysql+pymysql://mlh_analyse:s7l7jqX9MT6F9ROpwQyOIDn0YvbZQnPB@172.29.105.44:3306/mlh_?charset=utf8')
    # conn = create_engine('mysql+pymysql://root:1234@localhost:3306/mlh_data?charset=utf8')
    print(data_a)
    data_a.to_sql('category_entrance_amount', con=conn, if_exists='append', index=False)
    print('done')
