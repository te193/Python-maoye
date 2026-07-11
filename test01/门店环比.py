import pandas as pd
import pymysql
import re
import warnings
warnings.filterwarnings('ignore')
from Sql.qfsql import qfsql
qf=qfsql()

def get_data(x,y,z=9):
    sql1= f'''select 
    case when modp.warehouse_name='1007华强店自营' then '1007/1019华强店'
    when modp.warehouse_name='1019联营华强店' then '1007/1019华强店' else modp.warehouse_name end as '门店',
    sum(modp.quantity) as '销量',
    sum(modp.amount) as '销售金额',
    ifnull(sum(mopr.refund_amount),0) as '退款金额'
    from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no 
    left join mz_order_product_refund mopr on mopr.order_product_no=modp.order_product_no
    where date(mo.paid_time) between '2021-{z}-{x}' and '2021-9-{y}' group by 门店;'''
    data1=qf.data_fetcher_xiaochengxu(sql1)
    return data1



data_6_12=get_data(6,12,9)
data_30_5=get_data(30,5,8)
data_merge1=pd.merge(data_30_5,data_6_12,on='门店',how='inner')
data_merge1.columns=['门店','销量30','销售金额30','退款金额30','销量6','销售金额6','退款金额6']
data_merge1['销量环比']=(data_merge1['销量6']-data_merge1['销量30'])/data_merge1['销量30']
data_merge1['销售金额环比']=(data_merge1['销售金额6']-data_merge1['销售金额30'])/data_merge1['销售金额30']
data_merge1['退款金额环比']=(data_merge1['退款金额6']-data_merge1['退款金额30'])/data_merge1['退款金额30']
print(data_merge1[['门店', '销量30', '销量6', '销量环比', '销售金额30', '销售金额6', '销售金额环比', '退款金额30', '退款金额6', '退款金额环比']])