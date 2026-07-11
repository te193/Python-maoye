import pandas as pd
import matplotlib.pyplot as plt
import warnings
import seaborn as sns
warnings.filterwarnings('ignore')
from Sql.qfsql import qfsql
# 创建数据库连接对象
qf=qfsql()

# 显示中文
plt.rcParams['font.sans-serif']=['SimHei']
plt.rcParams['axes.unicode_minus']=False

# sql语句
sql1='''
 select order_no,member_id,order_amount,paid_time from mz_order where date(paid_time) between '2021-8-13' and '2021-9-13';
'''


# 加载原始数据
data1=qf.data_fetcher_xiaochengxu(sql1)
# 对数据进行清洗处理
data2=data1.groupby('member_id').agg({'order_no':'count','order_amount':'sum','paid_time':'max'})
data2['R']=(data2['paid_time'].max()-data2['paid_time']).dt.days
data3=data2[['R','order_no','order_amount']]
data3.columns=['R','F','M']

# 获取rfm维度表格
rfm=pd.DataFrame(data3,dtype=int)

# 判断如果值大于平均值设为1，小于设为0 R相反操作
for i in range(rfm.shape[1]):
    rfm.iloc[:,i][rfm.iloc[:,i]<rfm.iloc[:,i].mean()]=0
    rfm.iloc[:,i][rfm.iloc[:,i]>rfm.iloc[:,i].mean()]=1


# 对R进行特殊处理
data4=data3[['R']]
data4.iloc[:,0][data4.iloc[:,0]<data4.iloc[:,0].mean()]=1
data4.iloc[:,0][data4.iloc[:,0]>data4.iloc[:,0].mean()]=0
# 将处理后的R进行替换
rfm['R']=data4['R']


# 构造列表辅助添加用户标签
label_list=[]
for i in range(rfm.shape[0]):
    label_list.append(str(rfm.iloc[i,0])+str(rfm.iloc[i,1])+str(rfm.iloc[i,2]))

# 构建用户标签字典
labels={
    '111':'重要价值客户',
    '101':'重要发展客户',
    '011':'重要保持客户',
    '001':'重要挽留客户',
    '110':'一般价值客户',
    '100':'一般发展客户',
    '010':'一般保持客户',
    '000':'一般挽留客户'
}
# 添加用户标签
rfm['用户标签']=[labels[label_list[i]] for i in range(len(label_list))]

# 合并操作，获取内个用户对应的标签
data5=pd.merge(data1,rfm,left_on='member_id',right_index=True,how='left')

# 计算统计时间内总的交易金额
zong=data2['order_amount'].sum()

# 按照用户标签进行分组处理，计算每个层级内的交易金额与占比
data6=data5.groupby('用户标签').agg({'order_amount':'sum','member_id':'count'})
data6['占比']=data6['order_amount']/zong
print(data6)