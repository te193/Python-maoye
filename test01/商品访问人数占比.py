import pandas as pd
import pymysql
import re
import warnings
warnings.filterwarnings('ignore')
from Sql.qfsql import qfsql

qf=qfsql()

# 封装数据库连接方法
# def data_fetcher_maidian(stmt):
#     try:
#         con = pymysql.connect(host='172.29.105.152',
#                  port=3306,
#                  user='makeup_analyze',
#                  password='fda782eab1245981cf680e3708812e6c',
#                  database='mlh_event_tracking', charset='utf8')
#         data = pd.read_sql(stmt, con)
#         con.close()
#         return data
#     except Exception as e:
#         print('Error: {}'.format(e))



# 封装数据清洗方法
def get_data(data):
    # 正则匹配商品spu编码
    data['spu_no'] = data['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
    # 去除没有匹配到的数据
    data=data.loc[data['spu_no'].map(lambda x: len(x)>0)]
    data['spu_no']=data['spu_no'].map(lambda x:x[0])
    # 按spu编码分组，获取每个商品的访问人数
    data_f = data.groupby('spu_no').agg({'device_id': pd.Series.nunique})
    return data_f

# sql语句
sql1='''
 select device_id,page_name,params from mz_event_front_report_202109 where date(created_at) between '2021-9-06' and '2021-9-06';
'''
# 获取原始数据
data1 = qf.data_fetcher_maidian(sql1)




# 找出商品详情页的数据
data1_copy=data1.loc[data1['page_name']=='goods_detail']

# 对商品详情页的数据进行清洗
data2=get_data(data1)

# 获取总的访问人数
zong=len(data1['device_id'].unique())
# 获取单个商品的访问人数
shop_people=data2.loc[data2.index=='p7028317','device_id'][0]
print(zong,shop_people)
print(shop_people/zong)



