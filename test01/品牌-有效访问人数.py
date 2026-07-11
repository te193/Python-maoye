import pandas as pd
import pymysql
import re
import warnings
warnings.filterwarnings('ignore')

# 封装数据库连接方法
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

# 封装数据清洗方法
def get_data(data1,data2):
    # 正则匹配商品spu编码
    data1['spu_no'] = data1['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
    # 去除没有匹配到的数据
    data1=data1.loc[data1['spu_no'].map(lambda x: len(x)>0)]
    data1['spu_no']=data1['spu_no'].map(lambda x:x[0])
    data3=pd.merge(data1,data2,on='spu_no',how='inner')
    return data3


sql1='''
select launch_key,page_name,params,device_id from mz_event_front_report_202109 where date(created_at) between '2021-9-08' and '2021-9-08' and launch_key in(
select launch_key from mz_event_front_report_202109 where date(created_at) between '2021-9-08' and '2021-9-08' group by launch_key having max(`timestamp`)-min(`timestamp`)>3);
'''

sql2='''
select mp.spu_no,mb.brand_cname from mz_product mp left join mz_brand mb on mp.brand_id=mb.id;
'''

# 获取原始数据
data1 = data_fetcher_maidian(sql1)
# 找出商品详情页的数据
data1_copy=data1.loc[data1['page_name']=='goods_detail']
data2=data_fetcher_xiaochengxu(sql2)
data3=get_data(data1_copy,data2)[['device_id','brand_cname']]
data4=data3.groupby('brand_cname').agg({'device_id': pd.Series.nunique})
print(data4.sort_values('device_id', ascending=False))