import pandas as pd
import re
import warnings
warnings.filterwarnings('ignore')
from Sql.qfsql import qfsql
qf=qfsql()

# 定义map字典对手机型号进行映射处理
dict1={'Jkm':'Huawei','Peat00':'Oppo','Le2110':'Oneplus','Ana':'Huawei','Ele':'Huawei','V2049a':'Vivo','Oxf':'Honor','M2011k2c':'Xiaomi','Noh':'Huawei','Vog':'Huawei',
       'Lio':'Huawei','Pacm00':'Oppo','Pct':'Honor','Pcgm00':'Oppo','Pbem00':'Oppo','Sm':'Samsung','M2007j17c':'Xiaomi','Mi':'xiaomi','Vce':'Huawei','Els':'Huawei','Lya':'Huawei',
       'Blh':'Honor','Bmh':'Honor','Eml':'Huawei','Pegt00':'Oppo','Oce':'Huawei','Rmx1991':'Realme','Tas':'Huawei','Pafm00':'Oppo','Pcnm00':'Oppo','V1816a':'Vivo','Pahm00':'Oppo','Jef':'Huawei','Evr':'Huawei','Brq':'Huawei',
       'Mha':'Huawei','Peqm00':'Oppo','Pdpm00':'Oppo','Peem00':'Oppo','ina':'Huawei','Fla':'Huawei','Clt':'Huawei','Cdy':'Huawei','Hlk':'Huawei','Aqm':'Huawei','Pexm00':'Oppo','Wlz':'Huawei',
       'Hma':'Huawei','Yal':'Huawei','M2012k11ac':'Redmi','Sea':'Huawei','V2001a':'Vivo','Yok':'Honor','neo':'Huawei','M2006c3lc':'xiaomi','Ebg':'Honor','Epn':'Huawei','V2005a':'Vivo','Eer':'Huawei','Pclm50':'Oppo'
}

x=input('请输入想要查询的手机型号：')
# 定义sql查询语句
sql1='''
select phone_model,phone_num from mz_event_front_report_202109 where date(created_at) between '2021-9-10' and '2021-9-17'  and phone_num!=0
'''

print('正在读取sql数据。。。。')
# 获取数据
data1=qf.data_fetcher_maidian(sql1)
print('读取完成....')
# 拷贝数据进行数据清洗
data_model1=data1.copy()
# 通过正则初步获取手机型号
data_model1['model'] = data_model1['phone_model'].map(lambda x: re.findall('(.*?)##.*?',x))

# 获取正则匹配到的手机型号数据
data_model2=data_model1.loc[data_model1['model'].map(lambda x: len(x)>0)]
data_model2['model']=data_model2['model'].map(lambda x:x[0])

# 取出##iPhone这种形式的数据进行二度清洗
data_model3=data_model2[data_model2['model']=='']
data_model4=data_model2[~(data_model2['model']=='')]
data_model3['model']=data_model3['phone_model'].map(lambda x:x[2:])
data_model3['model']=data_model3['model'].map(lambda x:x.split('-')[0])
# 合并数据得到正则匹配到的数据
data_model5=pd.concat((data_model4,data_model3))

# 获取正则没有匹配到的数据进行数据的清洗
data_model6=data_model1.loc[data_model1['model'].map(lambda x: len(x)==0)]
# 先对其按空格进行拆分获取开头元素
data_model6['model']=data_model6['phone_model'].map(lambda x:x.split(' ')[0])
# 在对其按照-拆分获取手机型号或者手机型号编号
data_model6['model']=data_model6['model'].map(lambda x:x.split('-')[0])
# 合并获取正则没有匹配到的数据
data_model7=pd.concat((data_model5,data_model6))
# 将最终获取到的数据的手机型号进行格式化处理，全部首字母大写
data_model7['model']=data_model7['model'].map(lambda x:x.capitalize())

# 进行手机型号的映射处理
data_model7['model1']=data_model7['model'].map(dict1)
# 获取最终的用户数据
data_model7['model1'][data_model7.loc[:, 'model1'].isnull()] = data_model7['model']

# 获取单个手机型号的电话号码
data2=pd.DataFrame(data_model7[data_model7['model1']==x]['phone_num'].unique())
data2.set_index(0,inplace=True)
data2.to_csv(f'./data/{x}手机用户电话号码.csv')
print(f'{x}用户下载完成')