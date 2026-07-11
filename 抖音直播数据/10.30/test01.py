import pandas as pd
import re
import warnings
warnings.filterwarnings('ignore')
data_old=pd.read_csv(open('./data/原始数据/03.csv','r',encoding='utf8'))
for i in data_old.columns:
    data_old[i] = data_old[i].apply(str)
data_old['选购商品']=data_old['选购商品'].map(lambda x:x.strip())
data_old['商品规格']=data_old['商品规格'].map(lambda x:x.strip())
data_test=data_old
data_test['test01']=data_test['选购商品'].map(lambda x:x.split('【')[-1])
data_test['品牌']=data_test['test01'].map(lambda x:x.split('】')[0])
data_test['商品名']=data_test['test01'].map(lambda x:x.split('】')[-1])
data_test['商品名称']='【'+data_test['品牌']+'】'+data_test['商品名']+'规格：'+data_test['商品规格']
print('开始保存数据')
data_test.to_excel('./data/清洗后数据/data.xlsx',encoding='utf8',index=False)
print('保存完成')