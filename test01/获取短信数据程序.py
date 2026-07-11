import pandas as pd
import re
import warnings
warnings.filterwarnings('ignore')
from Sql.qfsql import qfsql
qf=qfsql()


# 用户下单sql查询
sql_order='''
select 
mo.member_id as '用户id',
mop.spu_no as '商品编号',
sum(mop.amount) as '支付金额',
count(distinct(mo.order_no)) '下单次数',
mcom.comment_grade as '评分',
max(mo.paid_time) as '最后购买时间',
max(mcom.created_at) as '最后评论时间'
from mz_order mo left join mz_order_product mop on mo.order_no=mop.order_no
left join mz_comment mcom on mcom.order_product_no=mop.order_product_no 
where date(mo.created_at) between '2021-9-01' and '2021-9-15' group by mo.member_id,mop.spu_no;
'''

# 用户加购品类SQL查询
sql_cart_cat='''
with a as (select mc.member_id as '用户id',
mc.spu_no as '商品编号',
mpc1.title  as'三级分类名称', 
mp.cat_id as '三级分类id',
mb.id as '品牌id', 
mb.brand_cn_name as '品牌',
mc.created_at as '加购时间'
from mz_cart mc left join mz_product mp on mc.spu_no=mp.spu_no
left join mz_product_category mpc1 on mpc1.id=mp.cat_id
left join mz_common_brand mb on mb.id=mp.brand_id
where date(mc.created_at) between '2021-9-01' and '2021-9-15' and mc.spu_no !=' ')
select 用户id,
三级分类id,
三级分类名称,
c1 as '加购件数'
from 
(select *,
 row_number() over(partition by 用户id order by c1 desc) as ranking
 from (select 用户id,三级分类id,三级分类名称,count(distinct(商品编号)) as c1 from a group by 用户id,三级分类名称) c) d
where d.ranking=1;
'''

# 用户加购品牌SQL查询
sql_cart_brand='''
with a1 as (
select 
mc.member_id as '用户id',
mc.spu_no as '商品编号',
mpc1.title  as'三级分类名称', 
mp.cat_id as '三级分类id',
mb.id as '品牌id', 
mb.brand_cn_name as '品牌',
mc.created_at as '加购时间'
from mz_cart mc left join mz_product mp on mc.spu_no=mp.spu_no
left join mz_product_category mpc1 on mpc1.id=mp.cat_id
left join mz_common_brand mb on mb.id=mp.brand_id
where date(mc.created_at) between '2021-9-01' and '2021-9-15' and mc.spu_no !=' ')
select 用户id,
品牌id,
品牌,
c1 as '加购件数',
最后加购时间
from 
(select *,
 row_number() over(partition by 用户id order by c1 desc) as ranking
 from (select 用户id,品牌id,品牌,count(distinct(商品编号)) as c1,max(加购时间) as '最后加购时间' from a1 group by 用户id,品牌) c) d
where d.ranking=1;
'''

#用户品类收藏查询sql
sql_colletion_cat='''
with a2 as (select 
mco.member_id as '用户id',
mco.spu_no as '商品编号',
mpc1.title  as'三级分类名称', 
mp.cat_id as '三级分类id', 
mb.brand_cn_name as '品牌',
mco.created_at as '收藏时间'
from mz_collection mco left join mz_product mp on mco.spu_no=mp.spu_no
left join mz_product_category mpc1 on mpc1.id=mp.cat_id
left join mz_common_brand mb on mb.id=mp.brand_id
where date(mco.created_at) between '2021-9-01' and '2021-9-15')
select 用户id,
三级分类id,
三级分类名称,
c1 as '收藏件数'
from 
(select *,
 dense_rank() over(partition by 用户id order by c1 desc) as ranking
 from (select 用户id,三级分类id,三级分类名称,count(distinct(商品编号)) as c1 from a2 group by 用户id,三级分类名称) c) d
where d.ranking=1;
'''


# 用户收藏品牌查询SQL
sql_colletion_brand='''
with a3 as (select 
mco.member_id as '用户id',
mco.spu_no as '商品编号',
mpc1.title  as'三级分类名称', 
mp.cat_id as '三级分类id',
mb.id as '品牌id', 
mb.brand_cn_name as '品牌',
mco.created_at as '收藏时间'
from mz_collection mco left join mz_product mp on mco.spu_no=mp.spu_no
left join mz_product_category mpc1 on mpc1.id=mp.cat_id
left join mz_common_brand mb on mb.id=mp.brand_id
where date(mco.created_at) between '2021-9-01' and '2021-9-15')
select 用户id,
品牌id,
品牌,
c1 as '收藏件数',
最后收藏时间
from 
(select *,
 row_number() over(partition by 用户id order by c1 desc) as ranking
 from (select 用户id,品牌id,品牌,count(distinct(商品编号)) as c1,max(收藏时间) as '最后收藏时间' from a3 group by 用户id,品牌) c) d
where d.ranking=1;
'''

# 用户浏览sql查询
sql_front='''
select launch_key,device_id,params,phone_num from mz_event_front_report_202109 where from_unixtime(timestamp) between '2021-9-01' and '2021-9-15' and page_name='goods_detail' and phone_num!=0;
'''

# 商品品类品牌SQL查询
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

# 用户查询
sql_member='''
select id,mobile from mz_member ;
'''

print('开始加载下单，加购，收藏等数据')
# 获取用户下单数据
data_order=qf.data_fetcher_xiaochengxu(sql_order)
# 获取用户加购品类数据
data_cart_cat=qf.data_fetcher_xiaochengxu(sql_cart_cat)
# 获取用户加购品牌数据
data_cart_brand=qf.data_fetcher_xiaochengxu(sql_cart_brand)
# 获取用户收藏品牌数据
data_colletion_brand=qf.data_fetcher_xiaochengxu(sql_colletion_brand)
# 获取用户收藏品类数据
data_colletion_cat=qf.data_fetcher_xiaochengxu(sql_colletion_cat)
print('加载完成，开始整合数据')
# 合并用户加购数据
data_merge_cart=pd.merge(data_cart_brand,data_cart_cat,on='用户id',how='left')
#重命名列
data_merge_cart.columns=['用户id','品牌id_加购','品牌名称_加购','加购件数_品牌','品类id_加购','品类名称_加购','加购件数_品类','最后加购时间']
# 合并用户收藏数据
data_merge_colletion=pd.merge(data_colletion_brand,data_colletion_cat,on='用户id',how='left')
# 重命名列
data_merge_colletion.columns=['用户id','品牌id_收藏','品牌名称_收藏','收藏件数_品牌','品类id_收藏','品类名称_收藏','收藏件数_品类','最后收藏时间']
# 合并用户下单数据和加购数据
data_merge1=pd.merge(data_order,data_merge_cart,on='用户id',how='left')
# 合并下单加购收藏等行为数据
data_merge2=pd.merge(data_merge1,data_merge_colletion,on='用户id',how='left')
print('下单加购数据整合完成')

# 封装访问商品数据方法
def get_data(data1,data2):
    data1['spu_no'] = data1['params'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?',x))
    data1=data1.loc[data1['spu_no'].map(lambda x: len(x)>0)]
    data1['spu_no']=data1['spu_no'].map(lambda x:x[0])
    data_merge2=pd.merge(data1,data2,left_on='phone_num',right_on='mobile',how='left')
    data=data_merge2[['id','spu_no','mobile']]
    return data

print('加载商品访问数据。。。')
# 获取用户访问商品数据
data_front=qf.data_fetcher_maidian(sql_front)
# 获取商品品类和品牌数据
data_cat=qf.data_fetcher_xiaochengxu(sql_cat)
# 获取所有用户数据
data_member=qf.data_fetcher_xiaochengxu(sql_member)

print('开始整合访问数据')
# 清洗访问数据并合并
data_merge=get_data(data_front,data_member)

# 计算统计时间内用户访问商品的次数
data_test=data_merge.groupby(['id','spu_no'],as_index=False)['mobile'].count()


# 合并计算数据与商品品牌数据
data_front3=pd.merge(data_test,data_cat,left_on='spu_no',right_on='spu_no',how='left')

print('整合全部数据')
# 合并得到所有数据
data=pd.merge(data_front3,data_merge2,left_on=['id','spu_no'],right_on=['用户id','商品编号'],how='left')
data['是否支付'] = 0
data['是否支付'][~(data.loc[:, '最后购买时间'].isnull())] = 1
print('数据整合完毕开始本地化存储')
data.to_excel('最终数据.xlsx')
print('存储完毕')
