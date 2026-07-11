import pandas as pd
import pymysql
import re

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


sql1='''
 select device_id,page_name,params from mz_event_front_report_202109 where date(created_at) between '2021-9-06' and '2021-9-06' and page_name='goods_detail';
'''
x=input('请输入商品spu编码：')
data1 = data_fetcher_maidian(sql1)
data1['spu_no'] = data1['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
data1=data1.loc[data1['spu_no'].map(lambda x: len(x)>0)]
data1['spu_no']=data1['spu_no'].map(lambda x:x[0])
data2=data1.groupby('spu_no').agg({'device_id':pd.Series.nunique})
try:
    print(data2.loc[data2.index==x,'device_id'][0])
except:
    print(0)