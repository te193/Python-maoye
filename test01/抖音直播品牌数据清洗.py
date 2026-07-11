import pandas as pd
import warnings
import numpy as np
warnings.filterwarnings('ignore')
data1=pd.read_csv(open('./data/直播原始数据/直播数据.csv','r',encoding='utf8'))
# 去除选购商品列两边的空格
data1['选购商品']=data1['选购商品'].map(lambda x:x.strip())
data1['商品规格']=data1['商品规格'].map(lambda x:x.strip())
# 选出所需数据列
data2=data1[['选购商品','商品规格','商品数量']]
# 对选购商品进行分割，取出所需数据
data2['teat01']=data2['选购商品'].map(lambda x:x.split('【')[-1])
data2['品牌']=data2['teat01'].map(lambda x:x.split('】')[0])
data2['test02']=data2['teat01'].map(lambda x:x.split('】')[-1])
data2['品名']=data2['test02'].map(lambda x:x.split('-')[0])
data2['序列号']=data2['test02'].map(lambda x:x.split('-')[-1])
# 去除第三方订单数据
data3=data2[data2['选购商品']!='欧珑无极乌龙香水200ml豪华礼盒']
# 将序列号不是数字的更改成0
data3.loc[~(data3['序列号'].map(lambda x:x.isdigit())),'序列号']='0'
# 删除临时列
data3.drop(columns=['teat01','test02'],inplace=True)
# 构建所需列
data3['品名+规格+序列号']=data3['品名']+data3['商品规格']+'-'+data3['序列号']
data4=data3[['选购商品','品牌','品名+规格+序列号','商品数量']]
data4.to_excel('./data/直播清洗数据/直播数据.xlsx')