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

# sql语句
sql1='''
select count(distinct(device_id)) as c1 from mz_event_front_report_202109 where date(created_at) between '2021-9-08' and '2021-9-08';
'''
sql2=f'''
select count(distinct(member_id)) as c2 from mz_order where date(paid_time) between '2021-9-08' and '2021-9-08';
'''

# 获取原始数据
data1=data_fetcher_maidian(sql1)
data2=data_fetcher_xiaochengxu(sql2)

print(data2['c2'][0] / data1['c1'][0])