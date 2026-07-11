import pandas as pd
import pymysql
import numpy as np
from Sql.qfsql import qfsql
import re
qf=qfsql()

sql1='''
 select phone_num,page_name,params,day(from_unixtime(timestamp)) as 'day' from mz_event_front_report_202201 where date(created_at) between '2022-1-1' and '2022-1-31' and page_name='goods_detail';
'''
sql2='select p.spu_no,cb.id,cb.brand_cn_name from mz_product p inner join mz_common_brand cb on p.brand_id=cb.id'
data1 = qf.data_fetcher_maidian(sql1,chunksize=100000)
data1['spu_no'] = data1['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
data1=data1.loc[data1['spu_no'].map(lambda x: len(x)>0)]
data1['spu_no']=data1['spu_no'].map(lambda x:x[0])
# data1.to_csv('./data.csv')
# data2=data1.groupby('spu_no').agg({'device_id':pd.Series.nunique})

data2=qf.data_fetcher_xiaochengxu(sql2)
df_merge=pd.merge(data1,data2,on='spu_no',how='left')
data3=df_merge.groupby(['id','brand_cn_name','day']).agg({'phone_num':pd.Series.nunique})
data3.reset_index(inplace=True)
data4=data3.groupby(['id','brand_cn_name']).agg({'phone_num':'mean'})
data4.reset_index(inplace=True)
data4.to_csv('./品牌访问人数.csv',index=False)
print('done')
# print(data2.sort_values('device_id',ascending=False)[:10])