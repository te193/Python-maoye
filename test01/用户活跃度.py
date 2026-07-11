import numpy as np
import pandas as pd
import warnings
import matplotlib.pyplot as plt
import seaborn as sns
warnings.filterwarnings('ignore')
from Sql.qfsql import qfsql
# 创建数据库连接对象
qf=qfsql()

# 图片中文可视化
plt.rcParams['font.sans-serif']=['SimHei']
plt.rcParams['axes.unicode_minus']=False

# 定义SQL语句
sql1='''
select order_no,member_id,order_amount,paid_time,created_at from mz_order where date(created_at) between '2020-1-1' and '2020-12-31'
'''

sql2='''
select 
mo.order_no,
mo.order_amount,
mo.member_id,
mop.quantity,
mop.spu_no,
mop.product_name,
mpc1.title  as'三级分类',  
ifnull (mpc2.title,mpc1.title ) as'二级分类' , 
ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'一级分类',
mop.brand_id,
mb.brand_cname as '品牌',
mo.created_at
from mz_order mo left join mz_order_product mop on mo.order_no=mop.order_no
left join mz_product_category mpc1 on mop.cat_id=mpc1.id
left join mz_product_category mpc2 on mpc2.id=mpc1.pid
left join mz_product_category mpc3 on mpc3.id=mpc2.pid 
left join mz_brand mb on mb.id=mop.brand_id
where date(mo.created_at) between '2020-1-01' and '2020-12-31'
'''

# 获取原始数据
data_org=qf.data_fetcher_xiaochengxu(sql1)

# 提取月份
data_org['month']=data_org['created_at'].dt.month

# 利用数据透视表获取每个用户在每个月份的下单笔数
frequency = data_org.pivot_table(index='member_id',columns='month',values='created_at',aggfunc='count')

# 填充空值
liveness=frequency.fillna(0)

# 以一月份为起始时间 定义各用户的层级
liveness.iloc[:,0][liveness.iloc[:,0]!=0]='新用户'
liveness.iloc[:,0][liveness.iloc[:,0]==0]='未注册用户'

# 定义个用户的层级数据
for i in range(1,liveness.shape[1]):
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='未注册用户')&(liveness.iloc[:,i]!=0)]='新用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='未注册用户')&(liveness.iloc[:,i]==0)]='未注册用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='新用户')&(liveness.iloc[:,i]!=0)]='活跃用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='新用户')&(liveness.iloc[:,i]==0)]='不活跃用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='不活跃用户')&(liveness.iloc[:,i]!=0)]='活跃用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='不活跃用户')&(liveness.iloc[:,i]==0)]='流失用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='流失用户')&(liveness.iloc[:,i]!=0)]='回流用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='流失用户')&(liveness.iloc[:,i]==0)]='流失用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='回流用户')&(liveness.iloc[:,i]!=0)]='活跃用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='回流用户')&(liveness.iloc[:,i]==0)]='不活跃用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='活跃用户')&(liveness.iloc[:,i]!=0)]='忠诚用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='活跃用户')&(liveness.iloc[:,i]==0)]='不活跃用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='忠诚用户')&(liveness.iloc[:,i]!=0)]='忠诚用户'
    liveness.iloc[:,i][(liveness.iloc[:,i-1]=='忠诚用户')&(liveness.iloc[:,i]==0)]='不活跃用户'

liveness_counts = liveness.apply(lambda x:pd.value_counts(x)).fillna(0)