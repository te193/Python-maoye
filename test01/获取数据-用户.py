import pandas as pd
import re
import warnings
warnings.filterwarnings('ignore')
from Sql.qfsql import qfsql
qf=qfsql()

# 定义访问sql查询
sql_front='''
select launch_key,device_id,params,phone_num,from_unixtime(timestamp)as '访问时间' from mz_event_front_report_202109 where date(created_at) between '20219-01' and '2021-9-15' and page_name='goods_detail' and phone_num!=0;
'''

# 定义商品品类SQL查询
sql_cat='''
select 
mp.spu_no,
mpc1.id  as'三级分类id',  
mpc1.title  as'三级分类名称',  
ifnull (mpc2.id,mpc1.id ) as'二级分类id' , 
ifnull (mpc2.title,mpc1.title ) as'二级分类名称' , 
ifnull (mpc3.id, (IFNULL(mpc2.id,mpc1.id)) )as'一级分类id',
ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'一级分类名称',
mb.id as '品牌id',
mb.brand_cn_name as '品牌名称'
from mz_product mp left join mz_product_category mpc1 on mp.cat_id=mpc1.id
left join mz_product_category mpc2 on mpc2.id=mpc1.pid
left join mz_product_category mpc3 on mpc3.id=mpc2.pid
left join mz_common_brand mb on mp.brand_id=mb.id
'''


# 定义用户下单行为数据查询
sql_order='''
select 
member_id as '用户id',
spu_no as '商品编号',
sum(original_price) as '应付金额',
count(spu_no) as '下单数',
sum(amount) as '下单总金额',
max(created_at) as '最后下单时间',
max(是否支付) as '是否支付',
sum(是否支付) as '支付订单数',
sum(case when paid_time is not null then amount else 0 end) as '支付金额',
max(paid_time) as '最后支付时间',
sum(nums) as '加购件数',
max(mc_created) as '最后加购时间',
max(mco_created) as '最后收藏时间',
max(comment_grade) as '评分',
max(mcom_created) as '最后评论时间'
from(
select mo.member_id,mop.spu_no,mop.original_price,mop.amount,mo.created_at,case when paid_time is not null then 1 else 0 end as '是否支付',mo.paid_time,mc.nums,mc.created_at as mc_created,mco.created_at as mco_created,mcom.comment_grade,mcom.created_at as mcom_created
from mz_order mo left join mz_order_product mop on mo.order_no=mop.order_no
left join mz_comment mcom on mcom.order_product_no=mop.order_product_no 
left join mz_cart mc on mc.member_id=mop.member_id and mc.spu_no=mop.spu_no and mc.sku_no=mop.sku_no
left join mz_collection  mco on mco.member_id=mop.member_id and mco.spu_no=mop.spu_no 
where date(mo.created_at) between '2021-9-01' and '2021-9-15' 
group by mo.member_id,mop.spu_no,mo.order_no order by member_id) a group by member_id,spu_no
'''

# 定义所有用户sql查询
sql_member='''
select id,mobile from mz_member;
'''

# 封装数据清洗的方法
def get_data(data1,data2,data3):
    # 正则匹配spu_no编码
    data1['spu_no'] = data1['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
    # 去除没有匹配到spu_no的数据
    data1=data1.loc[data1['spu_no'].map(lambda x: len(x)>0)]
    data1['spu_no']=data1['spu_no'].map(lambda x:x[0])
    # 合并访问，品牌，用户数据
    data_merge1=pd.merge(data1,data3,left_on='phone_num',right_on='mobile',how='left')
    data=data_merge1[['id','spu_no','mobile','访问时间']]
    data_count=data.groupby(['id','spu_no'],as_index=False).agg({'mobile':'count','访问时间':'max'})
    data_count.columns=['id','spu_no','访问次数','最后访问时间']
    data_merge2=pd.merge(data_count,data2,left_on='spu_no',right_on='spu_no',how='left')
    return data_merge2

print('开始加载用户访问行为数据...')
# 加载用户访问行为数据
data_front=qf.data_fetcher_maidian(sql_front)
print('正在加载商品品类数据')
# 加载商品品类数据
data_cat=qf.data_fetcher_xiaochengxu(sql_cat)
print('正在加载用户数据')
# 加载所有用户数据
data_member=qf.data_fetcher_xiaochengxu(sql_member)
print('清洗合并数据')
# 获取清洗后的用户访问行为数据
data_front1=get_data(data_front,data_cat,data_member)
print('加载用户下单行为数据')
# 加载用户下单行为数据
data_order=qf.data_fetcher_xiaochengxu(sql_order)

print('合并下单与访问数据')
# 将用户访问行为和下单行为数据进行合并
data=pd.merge(data_front1,data_order,left_on=['id','spu_no'],right_on=['用户id','商品编号'],how='left')

# 定义新的字段
data['是否下单'] = 0
data['是否下单'][~(data.loc[:, '最后下单时间'].isnull())] = 1
data['是否支付'] = 0
data['是否支付'][~(data.loc[:, '最后支付时间'].isnull())] = 1
data['是否加购'] = 0
data['是否加购'][~(data.loc[:, '最后加购时间'].isnull())] = 1
data['是否收藏'] = 0
data['是否收藏'][~(data.loc[:, '最后收藏时间'].isnull())] = 1
data['是否评论'] = 0
data['是否评论'][~(data.loc[:, '最后评论时间'].isnull())] = 1
# 将id作为索引
data.set_index('id',inplace=True)
# 格式化输出表格
data2=data[['spu_no','访问次数','三级分类id','三级分类名称','二级分类id','二级分类名称',
      '一级分类id','一级分类名称','品牌id','品牌名称','最后访问时间','是否下单','下单数','应付金额','下单总金额',
      '最后下单时间','是否支付','支付订单数','支付金额','最后支付时间','是否加购','加购件数','最后加购时间',
      '是否收藏','最后收藏时间','是否评论','评分','最后评论时间'
     ]]


# 本地化存储
data2.to_excel('./data/数据.xlsx')

# 填充缺失值数据
data3=data2.fillna(0)

# 本地化存储填充后的数据
data3.to_excel('./data/数据-填充.xlsx')

# 本地化存储访问行为数据
data_front1.to_excel('./data/访问行为表.xlsx')

# 本地化存储下单行为数
data_order.to_excel('./data/下单行为表.xlsx')