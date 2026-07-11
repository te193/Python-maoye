#2020年全国茂乐惠数据H5

import pandas as pd
import warnings 
import pymysql
import os



warnings.filterwarnings('ignore')


# 封装数据库连接函数
def data_fetcher(stmt):
    try:
        con = pymysql.connect(host='172.29.105.93',
                 port=3306, 
                 user='mlh_read',
                 password='5pw7t5pd1qxtloix3wps7h4nrcthgkfr',
                 database='maolehui', charset='utf8')
        data = pd.read_sql(stmt, con)
        con.close()
        return data
    except Exception as e:
        print('Error: {}'.format(e))

x=input('月份：')
y=input('日期：')

#购买订单
org_stmt1 = f'''
select distinct time1,name,title,order_no,sap_shop_id,shop_id,out_trade_no,id,
amount+(case when m1=1 then freight_amount else 0 end) as num1,
amount+(case when m2=1 then freight_amount else 0 end) as num3
from(
select distinct date(from_unixtime(o.paid_time)) as time1,g.name,c2.title,o.order_no,o.sap_shop_id,o.shop_id,o.out_trade_no,o.freight_amount,
row_number() over(partition by o.sap_shop_id,o.out_trade_no) as m1,
row_number() over(partition by o.sap_shop_id,c2.title,o.out_trade_no) as m2,
p.amount,p.id
from mao_order o
left join mao_shop g on g.id=o.shop_id 
left join mao_order_product p on p.order_id=o.id
left join mao_product_category c on p.cat_id=c.id 
left join mao_product_category c1 on c.pid=c1.id 
left join mao_product_category c2 on c1.pid=c2.id
where from_unixtime(o.paid_time) between '2022-{x}-{y} 00:00:00' and '2022-{x}-{y} 23:59:59'
and p.id is not null
and o.type=0
)a
'''
#退款订单
org_stmt2 = f'''
select distinct date(l.audit_at)as time1,g.name,o.shop_id,o.sap_shop_id,o.out_trade_no,l.refund_amount as num2,l.id as co,c2.title
from mao_order o
left join mao_shop g on g.id=o.shop_id 
inner join mao_order_product_apply_refund_log l on l.order_id=o.id
left join mao_order_product p on p.order_id=o.id and p.id=l.order_product_id
left join mao_product_category c on p.cat_id=c.id 
left join mao_product_category c1 on c.pid=c1.id 

left join mao_product_category c2 on c1.pid=c2.id
where l.audit_at between '2022-{x}-{y} 00:00:00' and '2022-{x}-{y} 23:59:59'
and l.status in ('2','5')
'''

data1 = data_fetcher(org_stmt1)
data2 = data_fetcher(org_stmt2)

print(len(data1))
print(len(data2))


# 判断是否有退货的数据
if len(data2)==0:
    # 获取美妆品牌的数据
    data11=data1.loc[data1["title"]=="美妆个护"]
    # 求出总的销售额
    b11=pd.DataFrame(data1.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False)['num1'].sum())
    # 求出总的订单数
    b12=data1.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False).agg({'out_trade_no': pd.Series.nunique})

    # 求出美妆的销售额
    b21=pd.DataFrame(data11.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False)['num3'].sum())

    # 求出美妆的订单数
    b22=data11.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False).agg({'out_trade_no': pd.Series.nunique})
    # 将表进行拼接操作
    d11= pd.merge(b12,b22,on=['time1','shop_id','sap_shop_id','name'], how='outer')
    d12= pd.merge(b11,b21,on=['time1','shop_id','sap_shop_id','name'], how='outer')
    p1= pd.merge(d11,d12,on=['time1','shop_id','sap_shop_id','name'], how='outer')

    p1['num2_x']=0
    p1['num2_y']=0
    p1['out_trade_no_x_y']=0
    p1['out_trade_no_y_y']=0

else:
    data11=data1.loc[data1["title"]=="美妆个护"]
    data21=data2.loc[data2["title"]=="美妆个护"]

    # 获取订单表总额数据
    b11=pd.DataFrame(data1.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False)['num1'].sum())
    b12=data1.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False).agg({'out_trade_no': pd.Series.nunique})

    # 获取退货订单表中的订单总额和订单数
    c11=pd.DataFrame(data2.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False)['num2'].sum())
    c12=data2.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False).agg({'out_trade_no': pd.Series.nunique})

    # 获取订单表中美妆的数据11
    b21=pd.DataFrame(data11.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False)['num3'].sum())
    b22=data11.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False).agg({'out_trade_no': pd.Series.nunique})

    # 获取退货订单表中美妆用户的数据
    c21=pd.DataFrame(data21.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False)['num2'].sum())
    c22=data21.groupby(['time1','sap_shop_id','name','shop_id'],as_index=False).agg({'out_trade_no': pd.Series.nunique})

    # 合并表格
    d11= pd.merge(b12,b22,on=['time1','shop_id','sap_shop_id','name'], how='outer')
    d12= pd.merge(b11,b21,on=['time1','shop_id','sap_shop_id','name'], how='outer')

    d13= pd.merge(c12,c22,on=['time1','shop_id','sap_shop_id','name'], how='outer')
    d14= pd.merge(c11,c21,on=['time1','shop_id','sap_shop_id','name'], how='outer')

    o1= pd.merge(d11,d12,on=['time1','shop_id','sap_shop_id','name'], how='outer')
    o2= pd.merge(d13,d14,on=['time1','shop_id','sap_shop_id','name'], how='outer')

    p1= pd.merge(o1,o2,on=['time1','shop_id','sap_shop_id','name'], how='outer')

p1 = p1.fillna(0)
p1['实际订单总额']=p1['num1']-p1['num2_x']
p1['美妆实际订单总额']=p1['num3']-p1['num2_y']
p1=p1.sort_values('time1',ascending=True)

p1.columns = ['日期','门店sap编号','门店','门店ID','总订单数', '美妆订单数', '订单总额', '美妆订单总额','退款订单数','美妆退款订单数','退款总额','美妆退款总额','实际订单总额','美妆实际订单总额']

if not os.path.exists(f'./data/月数据/2022年/{x}月'):
    os.makedirs(f'./data/月数据/2022年/{x}月')

# outfile= pd.ExcelWriter(f'./data/月数据/2022年/{x}月/H5-2022-{x}-{y}.xlsx')
p1.to_excel(f'./data/月数据/2022年/{x}月/H5-2022-{x}-{y}.xlsx',encoding='utf_8',index=False)
# outfile.save()
print(f"done H5 2022-{x}-{y} ")
