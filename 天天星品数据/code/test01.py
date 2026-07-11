import pandas as pd
import warnings
import os
from tqdm import tqdm
from Sql.qfsql import qfsql
warnings.filterwarnings('ignore')
qf=qfsql()

def get_sql(date,spu_no):
    sql1=f'''
    select 
    date(mo.paid_time) as 'date',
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
    where date(mo.paid_time) between '{date}' and '{date}'
    and modp.spu_no in ('{spu_no}')
    group by modp.spu_no
    '''
    return qf.data_fetcher_xiaochengxu(sql1)



def get_sql_4(date,spu_no):
    sql1=f'''
    select 
    date(mo.paid_time) as 'date',
    modp.spu_no ,
    # modp.sap_brand_name ,
    # modp.product_name ,
    count(distinct modp.member_id) as'人数',
    count(distinct mo.order_no) as'订单数',
    sum(modp.quantity) as '件数',
    count(distinct (case when modp.delivery_type=2 then mo.id end))as'快递订单数',
    count(distinct (case when modp.delivery_type=1 then mo.id end)) as '自提订单数',
    sum(modp.original_price*modp.quantity)as '原价',
    sum(modp.amount) as '实付'
    from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no 
    where date(mo.paid_time) between '{date}' and '{date}'
     and modp.id not in (
    select distinct d.id
    from mz_order_product_refund r
    inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
    inner join mz_order o on d.order_no=o.order_no
    where date(o.paid_time) between '{date}' and '{date}'
    and date(r.updated_at) between '{date}' and '{date}'
    and r.audit_status=80
    )
    and modp.spu_no in ('{spu_no}')
    group by modp.spu_no
    '''
    return qf.data_fetcher_xiaochengxu(sql1)



def get_sql_1(date,spu_no):
    sql1=f'''
    select
       date(time) as 'date',
       spu_no,
       count(distinct member_id) as '访问人数'
    from recommend_data where date(time) between '{date}' and '{date}'
    and type=1
    and spu_no in ('{spu_no}')
    group by spu_no
    '''
    return qf.data_fetcher_analyse(sql1)

def get_sql_2(date,spu_no):
    sql1=f'''
    select
       date(created_at) as 'date',
       spu_no,
       count(distinct member_id) as '加购人数'
from mz_cart where date(created_at) between '{date}' and '{date}'
and spu_no in ('{spu_no}')
group by spu_no
    '''
    return qf.data_fetcher_xiaochengxu(sql1)

def get_sql_3(date,spu_no):
    sql1=f'''
    select
       date(created_at) as'date',
       spu_no,
       count(distinct member_id) as '收藏人数'
from mz_collection mc where date(mc.created_at) between '{date}' and '{date}'
and spu_no in ('{spu_no}')
group by spu_no
    '''
    return qf.data_fetcher_xiaochengxu(sql1)

def get_sql_product_info(spu_no):
    sql1=f'''
    select
       mp.spu_no,
       mcb.brand_cn_name as '品牌',
       mp.name as '商品名称',
       mp.image as '主图连接'
        from mz_product mp left join mz_common_brand mcb on mp.brand_id = mcb.id
        where spu_no in('{spu_no}')
        group by spu_no
    '''
    return qf.data_fetcher_xiaochengxu(sql1)


def get_data(x):
    if not os.path.exists(f'../data/clean_data/天天星品/{x}月'):
        os.makedirs(f'../data/clean_data/天天星品/{x}月')
    df_zong=pd.DataFrame()
    df_zong_visit=pd.DataFrame()
    df_zong_cart=pd.DataFrame()
    df_zong_refund = pd.DataFrame()
    df_zong_collent=pd.DataFrame()
    df_product_info=pd.DataFrame()
    df_old=pd.read_excel(f'../data/old_data/{x}月天天星品原始数据.xlsx')
    for i in tqdm(df_old['date'].unique()):
        df1=df_old[df_old['date']==i]
        for j in df1['spu_no']:
            if j=='':
                continue
            df_product_info=df_product_info.append(get_sql_product_info(j))
            df_zong=df_zong.append(get_sql(i,j))
            df_zong_visit=df_zong_visit.append(get_sql_1(i,j))
            # df_zong_refund = df_zong_refund.append(get_sql_4(i, j))
            df_zong_cart=df_zong_cart.append(get_sql_2(i,j))
            df_zong_collent=df_zong_collent.append(get_sql_3(i,j))
    # data_1=pd.merge(df_old,df_product_info,on=['spu_no'],how='left')
    # data_1=pd.merge(data_1,df_zong_visit,df_zong_cart,df_zong_collent,df_zong,on=['date','spu_no'],how='left')
    # print(data_1.head())
    df_zong.to_excel(f'../data/clean_data/天天星品/{x}月/天天星品-销售.xlsx',index=False)
    df_zong_visit.to_excel(f'../data/clean_data/天天星品/{x}月/天天星品-访问.xlsx',index=False)
    df_zong_cart.to_excel(f'../data/clean_data/天天星品/{x}月/天天星品-加购.xlsx',index=False)
    df_zong_collent.to_excel(f'../data/clean_data/天天星品/{x}月/天天星品-收藏.xlsx',index=False)
    # df_zong_refund.to_excel(f'../data/clean_data/天天星品/{x}月/天天星品-销售-去除退款.xlsx',index=False)

if __name__ == '__main__':
    # x=input('月份')
    get_data('10')
    print('done')
