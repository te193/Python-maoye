import pandas as pd
import pymysql
import re



st = input('请输入想要查看的品类：')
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

sql1='''
 select device_id,page_name,params from mz_event_front_report_202109 where date(created_at) between '2021-9-05' and '2021-9-05' and page_name='goods_detail';
'''
data1 = data_fetcher_maidian(sql1)
data1['spu_no'] = data1['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
data1=data1.loc[data1['spu_no'].map(lambda x: len(x)>0)]
data1['spu_no']=data1['spu_no'].map(lambda x:x[0])

sql2 = '''select mp .spu_no ,mp.name,
mpc.title  as'三级分类',  
ifnull (mpc2.title,mpc.title ) as'二级分类' , 
ifnull (mpc3.title, (IFNULL(mpc2.title,mpc.title)) )as'一级分类',
mcb.brand_cn_name 
FROM mz_product mp 
left join mz_common_brand mcb on mp.brand_id =mcb.id 
left  join mz_product_category mpc  on mp.cat_id =mpc.id 
left   join mz_product_category mpc2  on mpc2.id=mpc.pid 
left join mz_product_category mpc3  on mpc3.id=mpc2.pid ;'''


sql3='''
select count(distinct(device_id)) as c1 from mz_event_front_report_202109 where date(created_at) between '2021-9-05' and '2021-9-05';
'''


data2=data_fetcher_xiaochengxu(sql2)
data_merge1=pd.merge(data1,data2,on='spu_no',how='inner')
data_f=data_merge1[['device_id','spu_no','name','一级分类']]

data_frout=data_fetcher_maidian(sql3)

data_zong=data_frout['c1'][0]
print(data_zong)

data_cat=len(data_f.loc[data_f['一级分类']==st]['device_id'].unique())
print(data_cat)
print(data_cat/data_zong)