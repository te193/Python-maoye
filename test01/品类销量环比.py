import pandas as pd
import pymysql
import warnings
warnings.filterwarnings('ignore')

def data_fetcher_xiaochengxu(stmt):
    try:
        con = pymysql.connect(host='172.29.105.158',
                 port=3306,
                 user='makeup_analyze',
                 password='fda782eab1245981cf680e3708812e6c',
                 database='mlh_core', charset='utf8')
        data = pd.read_sql(stmt, con)
        con.close()
        return data
    except Exception as e:
        print('Error: {}'.format(e))

sql_9_4='''
select distinct(一级分类),sum(apply_amount) as s1 from 
(
select 
mo.order_no,
mo.order_amount,
mop.quantity,
mopr.apply_amount,
mop.product_name,
mpc1.title  as'三级分类',  
ifnull (mpc2.title,mpc1.title ) as'二级分类' , 
ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'一级分类'
from mz_order mo inner join mz_order_product mop on mo.order_no=mop.order_no
left join mz_order_product_refund mopr on mopr.order_product_no=mop.order_product_no
left join mz_product_category mpc1 on mop.cat_id=mpc1.id
left join mz_product_category mpc2 on mpc2.id=mpc1.pid
left join mz_product_category mpc3 on mpc3.id=mpc2.pid 
where date(mopr.created_at) between '2021-9-04' and '2021-9-04') b group by 一级分类;
'''

sql_9_5='''
select distinct(一级分类),sum(apply_amount) as s1 from 
(
select 
mo.order_no,
mo.order_amount,
mop.quantity,
mopr.apply_amount,
mop.product_name,
mpc1.title  as'三级分类',  
ifnull (mpc2.title,mpc1.title ) as'二级分类' , 
ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'一级分类'
from mz_order mo inner join mz_order_product mop on mo.order_no=mop.order_no
left join mz_order_product_refund mopr on mopr.order_product_no=mop.order_product_no
left join mz_product_category mpc1 on mop.cat_id=mpc1.id
left join mz_product_category mpc2 on mpc2.id=mpc1.pid
left join mz_product_category mpc3 on mpc3.id=mpc2.pid 
where date(mopr.created_at) between '2021-9-05' and '2021-9-05') b group by 一级分类;
'''

data_9_5=data_fetcher_xiaochengxu(sql_9_5)
data_9_4=data_fetcher_xiaochengxu(sql_9_4)
data_merge1=pd.merge(data_9_5,data_9_4,on='一级分类',how='inner')
data_merge1.columns=['品类','9-5退款金额','9-4退款金额']
data_merge1['环比']=(data_merge1['9-5退款金额']-data_merge1['9-4退款金额'])/data_merge1['9-4退款金额']
print(data_merge1.sort_values('环比', ascending=False))