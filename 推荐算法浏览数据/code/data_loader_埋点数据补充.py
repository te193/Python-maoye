import threading
import time

import pandas as pd
import datetime
from Sql.qfsql import qfsql
import warnings
import re
from sqlalchemy import create_engine
warnings.filterwarnings('ignore')
qf=qfsql()


def get_time():
    time_now=datetime.datetime.now()
    time_yesterday=time_now-datetime.timedelta(1)
    month = time_yesterday.month
    if month < 10:
        month='0'+str(month)
    else:
        month=month
    time_yesterday=time_yesterday.strftime('%Y-%m-%d')
    return time_yesterday,month

def get_data(time_yesterday,month):
    # time_yesterday,month=get_time()
    print(time_yesterday,month)

    sql_front = f'''
        select
           phone_num,
           page_name,
           event_type,
           event_id,
           params,
           '1' as 'type',
           date_format(from_unixtime(timestamp),'%Y-%m-%d %H') as 'time'
    from mz_event_front_report_2022{month} where date(from_unixtime(timestamp)) between '{time_yesterday}' and '{time_yesterday}'
    and phone_num!=0
    and page_name in ('goodsDetail','GgGoodsInfoVC','goods_detail.GoodsDetailScrollActivity','goods_detail')
    and event_id='viewAppear'
    '''
    sql_pay = f'''
        select
           modp.member_id,
           modp.spu_no,
           '4' as 'type',
            date_format(paid_time,'%Y-%m-%d %H') as 'time'
    from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
    where date(mo.paid_time) between'{time_yesterday}' and '{time_yesterday}'
    '''
    sql_cart = f'''
        select
           mc.member_id,
            case when mc.spu_no=' ' then mc.target_no else mc.spu_no end as 'spu_no',
           '2' as 'type',
           date_format(mc.created_at,'%Y-%m-%d %H') as 'time'
    from mz_cart mc where date(mc.created_at) between '{time_yesterday}' and '{time_yesterday}'
    '''
    sql_collection = f'''
    select
           mc.member_id,
           mc.spu_no,
           '3' as 'type',
           date_format(mc.created_at,'%Y-%m-%d %H') as 'time'
    from mz_collection mc where date(mc.created_at) between '{time_yesterday}' and '{time_yesterday}'
    '''
    sql_commen = f'''
    select
           mc.member_id,
           mc.spu_no,
           case when mc.comment_grade<4 then -1 else 5 end as 'type',
          date_format(mc.created_at,'%Y-%m-%d %H') as 'time'
    from mz_comment mc  where date(created_at) between '{time_yesterday}' and '{time_yesterday}'
    '''
    sql_member = '''
        select id,mobile from mz_member
    '''
    sql_spu_no = '''
    select
    mp.spu_no ,
    mp.id as 'product_id',
    mcb.id as 'brand_id',
    mpc.id  as'cat_3',
    ifnull (mpc2.id,mpc.id ) as'cat_2' ,
    ifnull (mpc3.id, (IFNULL(mpc2.id,mpc.id)) )as'cat_1'
    from mz_product mp
    left join mz_common_brand mcb on mp.brand_id= mcb.id
    left join mz_product_category mpc on mpc.id=mp.cat_id
    left join mz_product_category mpc2 on mpc.pid =mpc2.id
    left join mz_product_category mpc3 on mpc2.pid= mpc3.id
    '''
    data_spu_no = qf.data_fetcher_xiaochengxu(sql_spu_no)
    data_pay = qf.data_fetcher_xiaochengxu(sql_pay)
    data_cart = qf.data_fetcher_xiaochengxu(sql_cart)
    data_collection = qf.data_fetcher_xiaochengxu(sql_collection)
    data_comment = qf.data_fetcher_xiaochengxu(sql_commen)
    data_member = qf.data_fetcher_xiaochengxu(sql_member)
    data_front = qf.data_fetcher_maidian(sql_front)
    return data_spu_no, data_pay, data_cart,data_collection,data_comment,data_member,data_front

# def get_data_re(df1,params='spu_no'):
#     if df1.shape[0] !=0:
#         df1[params] = df1['params'].map(lambda x: re.findall(f'.*?"{params}":"(.*?)".*?', x))
#         df2 = df1[df1[params].map(lambda x: len(x) > 0)]
#         df2[params] = df2[params].map(lambda x: x[0])
#         return df2
#     else:
#         df1[params]='nan'
#         return df1


def get_data_re(df1,params='spu_no'):
    if df1.shape[0] !=0:
        df2 = df1.copy()
        df2[params] = df1['params'].map(lambda x: re.findall('.*?"id":"(.*?)","is_seckill".*?', x))
        df2 = df2[df2[params].map(lambda x: len(x) > 0)]
        df2[params] = df2[params].map(lambda x: x[0])
        df1[params] = df1['params'].map(lambda x: re.findall('.*?spu_no":"(.*?)".*?', x))
        df1 = df1[df1[params].map(lambda x: len(x) > 0)]
        df1[params] = df1[params].map(lambda x: x[0])
        return df2.append(df1, ignore_index=True)
    else:
        df1[params]='nan'
        return df1

def data_clearn(time_yesterday,month):
    # 获取数据
    data_spu_no,data_pay,data_cart,data_collection,data_comment,data_member,data_front=get_data(time_yesterday,month)
    # 正则获取sp编码
    data_front_1 = get_data_re(data_front)
    # 浏览数据去重
    data_front_2 = data_front_1[['phone_num', 'spu_no', 'type', 'time']].drop_duplicates()
    # 匹配用户id
    data_front_3 = pd.merge(data_front_2, data_member, left_on='phone_num', right_on='mobile', how='inner')
    # 更改列名
    data_front_3.rename(columns={'id': 'member_id'}, inplace=True)
    # 取出想要的字段
    data_front_4 = data_front_3[['member_id', 'spu_no', 'type', 'time']]
    # 合并数据，直接加在后面就行
    data = data_front_4.append([data_cart, data_collection, data_pay, data_comment], ignore_index=True)
    # 合并商品分类信息
    data_1 = pd.merge(data, data_spu_no, on=['spu_no'], how='inner')

    # data_1[['brand_id', 'cat_3', 'cat_2', 'cat_1']] = data_1[['brand_id', 'cat_3', 'cat_2', 'cat_1']].astype(int)
    # 更改输出格式
    data_2 = data_1[['member_id', 'spu_no', 'cat_3', 'cat_2', 'cat_1', 'brand_id', 'type', 'time']]
    data_2=data_2[data_2['type']=='1']
    return data_2

def run1(time_yesterday,month,conn):
    recommend_data = data_clearn(time_yesterday,month)
    print(recommend_data.head())
    recommend_data.to_sql('recommend_data', con=conn, if_exists='append', index=False, chunksize=20000)


if __name__ == '__main__':
    # conn = create_engine('mysql+pymysql://hanswang:J5fj72ImdbfKtjB8nl1BnvWJE8W3Wq@rm-bp1v5ihz793i9h1391o.mysql.rds.aliyuncs.com:3306/mlh_data?charset=utf8')
    conn = create_engine('mysql+pymysql://mlh_analyse:s7l7jqX9MT6F9ROpwQyOIDn0YvbZQnPB@172.29.105.44:3306/mlh_?charset=utf8')
    # conn = create_engine('mysql+pymysql://root:1234@localhost:3306/mlh_data?charset=utf8')
    list1=['2022-10-24','2022-10-25','2022-10-26','2022-10-27','2022-10-28','2022-10-29','2022-10-30','2022-10-31']
    list2=['2022-11-1','2022-11-2','2022-11-3','2022-11-4','2022-11-5','2022-11-6','2022-11-7']
    for i in list2:
        recommend_data=data_clearn(i,'11')
        print(recommend_data.head())
        recommend_data.to_sql('recommend_data', con=conn, if_exists='append', index=False,chunksize=20000)
        # break
    # list3=[]
    # list4=[]
    # t1=threading.Thread(target=run1,args=('2022-10-24','10',conn))
    # list3.append(t1)
    # t2=threading.Thread(target=run1,args=('2022-10-25','10',conn))
    # list3.append(t2)
    # t3=threading.Thread(target=run1,args=('2022-10-26','10',conn))
    # list3.append(t3)
    # t4=threading.Thread(target=run1,args=('2022-10-27','10',conn))
    # list3.append(t4)
    # t5=threading.Thread(target=run1,args=('2022-10-28','10',conn))
    # list3.append(t5)
    # t6=threading.Thread(target=run1,args=('2022-10-29','10',conn))
    # list3.append(t6)
    # t7=threading.Thread(target=run1,args=('2022-10-30','10',conn))
    # list3.append(t7)
    # t8=threading.Thread(target=run1,args=('2022-10-31','10',conn))
    # list3.append(t8)
    # for i in list3:
    #     i.start()
    #     list4.append(i)
    # time.sleep(1)
    # for j in list4:
    #     j.join()
    # print('done')