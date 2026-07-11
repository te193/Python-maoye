import pandas as pd
import warnings
import os
from tqdm import tqdm
from Sql.qfsql import qfsql
warnings.filterwarnings('ignore')
qf=qfsql()

def get_sql(start_time, end_time,spu_no):

    sql1=f'''
    select 
    # date(mo.paid_time) as '日期',
    '{str(start_time)[:10]}' as 'start_time',
    '{str(end_time)[:10]}' as 'end_time',
    modp.spu_no ,
    modp.sap_brand_name ,
    modp.product_name ,
    count(distinct modp.member_id) as'人数',
    count(distinct mo.order_no) as'订单数',
    sum(modp.quantity) as '件数',
    count(distinct (case when modp.delivery_type=2 then mo.id end))as'快递订单数',
    count(distinct (case when modp.delivery_type=1 then mo.id end)) as '自提订单数',
    sum(modp.original_price*modp.quantity)as '原价',
    sum(modp.amount) as '实付'
    from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no 
    where date(mo.paid_time) between '{start_time}' and '{end_time}'
    and modp.spu_no in ('{spu_no}')
    group by modp.spu_no
    '''
    # print(sql1)
    return qf.data_fetcher_xiaochengxu(sql1)



def get_sql_4(start_time, end_time,spu_no):
    sql1=f'''
    select 
    # date(mo.paid_time) as '日期',
    '{str(start_time)[:10]}' as 'start_time',
    '{str(end_time)[:10]}' as 'end_time',
    modp.spu_no ,
    modp.sap_brand_name ,
    modp.product_name ,
    count(distinct modp.member_id) as'人数',
    count(distinct mo.order_no) as'订单数',
    sum(modp.quantity) as '件数',
    count(distinct (case when modp.delivery_type=2 then mo.id end))as'快递订单数',
    count(distinct (case when modp.delivery_type=1 then mo.id end)) as '自提订单数',
    sum(modp.original_price*modp.quantity)as '原价',
    sum(modp.amount) as '实付'
    from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no 
    where date(mo.paid_time) between '{start_time}' and '{end_time}'
    and modp.id not in (
    select distinct d.id
    from mz_order_product_refund r
    inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
    inner join mz_order o on d.order_no=o.order_no
    where date(o.paid_time) between '{start_time}' and '{end_time}'
    and date(r.updated_at) between '{start_time}' and '{end_time}'
    and r.audit_status=80
    )
    and modp.spu_no in ('{spu_no}')
    
    group by modp.spu_no
    '''
    return qf.data_fetcher_xiaochengxu(sql1)

def get_sql_1(start_time,end_time,spu_no):
    sql1=f'''
    select
       # date(mo.paid_time) as '日期',
    '{str(start_time)[:10]}' as 'start_time',
    '{str(end_time)[:10]}' as 'end_time',
       spu_no,
       count(distinct member_id) as '访问人数'
    from recommend_data where date(time) between '{start_time}' and '{end_time}'
    and type=1
    and spu_no in ('{spu_no}')
    group by spu_no
    '''
    return qf.data_fetcher_analyse(sql1)

def get_sql_2(start_time,end_time,spu_no):
    sql1=f'''
    select
       # date(mo.paid_time) as '日期',
    '{str(start_time)[:10]}' as 'start_time',
    '{str(end_time)[:10]}' as 'end_time',
       spu_no,
       count(distinct member_id) as '加购人数'
from mz_cart where date(created_at) between '{start_time}' and '{end_time}'
and spu_no in ('{spu_no}')
group by spu_no
    '''
    return qf.data_fetcher_xiaochengxu(sql1)

def get_sql_3(start_time,end_time,spu_no):
    sql1=f'''
    select
       # date(mo.paid_time) as '日期',
    '{str(start_time)[:10]}' as 'start_time',
    '{str(end_time)[:10]}' as 'end_time',
       spu_no,
       count(distinct member_id) as '收藏人数'
from mz_collection mc where date(mc.created_at) between '{start_time}' and '{end_time}'
and spu_no in ('{spu_no}')
group by spu_no
    '''
    return qf.data_fetcher_xiaochengxu(sql1)


def get_data():
    x=input('月份')
    if not os.path.exists(f'../data/clean_data/{x}月/大牌试用'):
        os.makedirs(f'../data/clean_data/{x}月/大牌试用')
    df_zong=pd.DataFrame()
    df_zong_refund=pd.DataFrame()
    df_zong_visit=pd.DataFrame()
    df_zong_cart=pd.DataFrame()
    df_zong_collent=pd.DataFrame()
    df_old=pd.read_excel(f'../data/old_data/{x}月大牌试用原始数据.xlsx')
    for i in tqdm(df_old['start_time'].unique()):
        df1=df_old[df_old['start_time']==i]
        for j in tqdm(df1['spu_no']):
            z = df1['end_time'].unique()[0]
            print(z)
            if j=='':
                continue
            df_zong=df_zong.append(get_sql(i,z,j))
            df_zong_refund=df_zong_refund.append(get_sql_4(i,z,j))
            df_zong_visit=df_zong_visit.append(get_sql_1(i,z,j))
            df_zong_cart=df_zong_cart.append(get_sql_2(i,z,j))
            df_zong_collent=df_zong_collent.append(get_sql_3(i,z,j))
    df_zong.to_excel(f'../data/clean_data/{x}月/大牌试用/大牌试用-销售.xlsx',index=False)
    df_zong_visit.to_excel(f'../data/clean_data/{x}月/大牌试用/大牌试用-访问.xlsx',index=False)
    df_zong_cart.to_excel(f'../data/clean_data/{x}月/大牌试用/大牌试用-加购.xlsx',index=False)
    df_zong_collent.to_excel(f'../data/clean_data/{x}月/大牌试用/大牌试用-收藏.xlsx',index=False)
    df_zong_refund.to_excel(f'../data/clean_data/{x}月/大牌试用/大牌试用-销售-去除退款.xlsx',index=False)

if __name__ == '__main__':
    get_data()
    print('done')
