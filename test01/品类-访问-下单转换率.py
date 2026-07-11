import pandas as pd
import pymysql
import re
import warnings
warnings.filterwarnings('ignore')
def data_fetcher_maidian(stmt):
    try:
        con = pymysql.connect(host='172.29.105.152',
                 port=3306,
                 user='makeup_analyze',
                 password='fda782eab1245981cf680e3708812e6c',
                 database='mlh_event_tracking', charset='utf8')
        data = pd.read_sql(stmt, con)
        con.close()
        return data
    except Exception as e:
        print('Error: {}'.format(e))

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

sql_9_5='''
 select device_id,page_name,params from mz_event_front_report_202109 where date(created_at) between '2021-9-05' and '2021-9-05' and page_name='goods_detail';
'''

sql_cat = '''select mp .spu_no ,
mpc.title  as'三级分类',  
ifnull (mpc2.title,mpc.title ) as'二级分类' , 
ifnull (mpc3.title, (IFNULL(mpc2.title,mpc.title)) )as'一级分类',
mcb.brand_cn_name 
FROM mz_product mp 
left join mz_common_brand mcb on mp.brand_id =mcb.id 
left  join mz_product_category mpc  on mp.cat_id =mpc.id 
left   join mz_product_category mpc2  on mpc2.id=mpc.pid 
left join mz_product_category mpc3  on mpc3.id=mpc2.pid ;'''


def get_data(data1,data2):
    data1['spu_no'] = data1['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
    data1=data1.loc[data1['spu_no'].map(lambda x: len(x)>0)]
    data1['spu_no']=data1['spu_no'].map(lambda x:x[0])
    data_merge1=pd.merge(data1,data2,on='spu_no',how='inner')
    data_f=data_merge1[['device_id','spu_no','一级分类']]
    data3=data_f.groupby('一级分类').agg({'device_id':pd.Series.nunique}).sort_values('device_id',ascending=False)
    return data3

data_9_5=data_fetcher_maidian(sql_9_5)

data_caid=data_fetcher_xiaochengxu(sql_cat)

data_95=get_data(data_9_5,data_caid)


sql_9_5_order='''
select count(distinct(member_id)) as c1
from 
(select 
mo.order_no,
mop.product_name,
mo.member_id,
mpc1.title  as'三级分类',  
ifnull (mpc2.title,mpc1.title ) as'二级分类' , 
ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'一级分类'
from  mz_order mo left join mz_order_product mop on mo.order_no=mop.order_no
left join mz_product_category mpc1 on mpc1.id=mop.cat_id
left join mz_product_category mpc2 on mpc2.id=mpc1.pid
left join mz_product_category mpc3 on mpc3.id=mpc2.pid
where date(mo.paid_time) between '2021-9-05' and '2021-9-05') as c where c.`一级分类`='护肤' ;
'''
data_order_95=data_fetcher_xiaochengxu(sql_9_5_order)

print((data_order_95['c1'][0]) / (data_95.loc[data_95.index == '护肤', 'device_id'][0]))