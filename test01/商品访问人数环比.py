import pandas as pd
import pymysql
import warnings
import re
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

sql_9_05='''
 select device_id,page_name,params from mz_event_front_report_202109 where date(created_at) between '2021-9-05' and '2021-9-05' and page_name='goods_detail';
'''

sql_9_04='''
 select device_id,page_name,params from mz_event_front_report_202109 where date(created_at) between '2021-9-04' and '2021-9-04' and page_name='goods_detail';
'''

sql_product='''
select spu_no,name from mz_product;
'''

def get_data(data1,data2):
    data1['spu_no'] = data1['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
    data1=data1.loc[data1['spu_no'].map(lambda x: len(x)>0)]
    data1['spu_no']=data1['spu_no'].map(lambda x:x[0])
    data_merge1=pd.merge(data1,data2,on='spu_no',how='inner')
    data3=data_merge1.groupby('name').agg({'device_id':pd.Series.nunique}).sort_values('device_id',ascending=False)
    return data3

data_9_4=data_fetcher_maidian(sql_9_04)
data_9_5=data_fetcher_maidian(sql_9_05)

data_product=data_fetcher_xiaochengxu(sql_product)

data_94=get_data(data_9_4,data_product)
data_95=get_data(data_9_5,data_product)

data_merge1=pd.merge(data_95,data_94,on='name',how='inner')

data_merge1.columns=['95访问人数','94访问人数']

data_merge1['环比']=(data_merge1['95访问人数']-data_merge1['94访问人数'])/data_merge1['94访问人数']

print(data_merge1.sort_values('环比', ascending=False)[:10])