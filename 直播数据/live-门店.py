"""
Created on 2021/6/22

@author: Hans
"""

import pandas as pd 
import pymysql 
import warnings
import requests 
import pymysql 

from sqlalchemy import create_engine
warnings.filterwarnings('ignore')

hmm = '''茂美：172.29.105.152  all_read  fda782eab1245981cf680e3708812e6c '''
h5 = '''172.29.105.150 all_read 333109eb4fed6ae40018bd154581f4a2'''


def data_fetcher(stmt, con_type=1):
    try:
        if con_type == 1:
            con = pymysql.connect(host='172.29.105.158', 
                                  port=3306, 
                                  user='makeup_analyze',
                                  password='fda782eab1245981cf680e3708812e6c',
                                  database='mlh_core', charset='utf8')
        elif con_type == 2:
            con = pymysql.connect(host='172.29.105.150',
                                  port=3306,
                                  user='mlh_read',
                                  password='5pw7t5pd1qxtloix3wps7h4nrcthgkfr',
                                  database='maolehui',
                                  charset='utf8')
        elif con_type == 3:
            con = pymysql.connect(host='172.29.105.109', 
                                  port=3306, 
                                  user='crm_read',
                                  password='M7HnLmXp4vE8InQr7x3tCyGv3q3sC6rGgM3nFiEc0zMcP9yJcX7sVwCjM8ChEp8t',
                                  database='myh_core', charset='utf8')
        else:
            print('Please type in the right connection type(1,2,3)!')
            return None 
        data = pd.read_sql(stmt, con)
        data = data.drop_duplicates()
        con.close()
        return data
    except Exception as e:
        print('Error: {}'.format(e))
        

def get_date():
    data=pd.read_excel("ldata.xlsx")#['sup'].values.tolist()


    live_day= data["当天直播时间"][0]
    sap_brand_name=data['品牌'][0]
    live_start=data['直播开始时间'][0]
    live_end=data['直播结束数据'][0]
    live_org=data['门店号'][0]

    return(live_day,sap_brand_name,live_start,live_end,live_org)
    
def get_alldata():
    ##当天品牌总销售额
    all_day_sql='''
    select distinct date(o.paid_time) as '直播时间',mcb.brand_cn_name as dd,case WHEN d.warehouse_name ='1007华强店自营' then'1007/1019华强店'
WHEN d.warehouse_name ='1019联营华强店' then'1007/1019华强店'
ELSE d.warehouse_name END as'门店',
case when d.org_code='1019' then '1007/1019' 
WHEN d.org_code='1007' then '1007/1019' 
else d.org_code end  as '门店号',
count(distinct o.id)as'单日总销售订单',
sum(d.original_price*d.quantity) as '单日总销售额(原价)',
sum(d.amount)+sum(d.freight_amount)  as  '单日总销售额(实付)'
from mz_order o 
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no 
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no 
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id 
where  DATE (o.paid_time)  = '{}' 
and mcb.brand_cn_name  in({})
and d.org_code  in ({})
group by dd,门店号
    '''.format(get_date()[0], get_date()[1],get_date()[4])
    # print(all_day_sql)
    
    res_all_day=data_fetcher(all_day_sql)
    #print(res_all_day)
    
    
    ###直播时间段销售额 
    
    live_time_sql='''select distinct date(o.paid_time) as '直播时间1',mcb.brand_cn_name as dd,
case when d.org_code='1019' then '1007/1019' 
WHEN d.org_code='1007' then '1007/1019' 
else d.org_code end  as '门店号',
count(distinct o.id)as'直播时段销售订单',
sum(d.original_price*d.quantity) as '直播时段销售额（原价）',
sum(d.amount)+sum(d.freight_amount)  as  '直播时段销售额（实付）'
from mz_order o 
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no 
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no 
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id 
where   o.paid_time  BETWEEN '{}' and '{}' 
and mcb.brand_cn_name  in({})
and d.org_code  in ({})
group by dd,门店号
    '''.format(get_date()[2], get_date()[3],get_date()[1],get_date()[4])
    #print(live_time_sql)
    
    res_live_time=data_fetcher(live_time_sql)
    #print(res_live_time)
    
    ### 近30日平均
    
    avg_30_sql='''select distinct dd,门店号,avg(co2) as'近30日平均销售额'
from(
select distinct date(o.paid_time),mcb.brand_cn_name as dd,
case WHEN d.warehouse_name ='1007华强店自营' then'1007/1019华强店'
WHEN d.warehouse_name ='1019联营华强店' then'1007/1019华强店'
ELSE d.warehouse_name END as'门店',
case when d.org_code='1019' then '1007/1019' 
WHEN d.org_code='1007' then '1007/1019' 
else d.org_code end  as '门店号',
count(distinct o.id) as co1,sum(d.amount)+sum(d.freight_amount) as co2
from mz_order o 
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no 
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no 
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id 
where date (o.paid_time) between DATE_ADD('{}', INTERVAL -29 DAY) and '{}'
and mcb.brand_cn_name in({})
and d.org_code  in ({})
group by date(o.paid_time),门店号
)a group by dd,门店号
    '''.format(get_date()[0], get_date()[0],get_date()[1],get_date()[4])
    #print(avg_30_sql)
    
    res_avg_30=data_fetcher(avg_30_sql)
    #print(res_avg_30)
    
    ###最近一周平均
    avg_7_sql='''select distinct dd,门店号,avg(co2) as'近一周平均销售额'
from(
select distinct date(o.paid_time),mcb.brand_cn_name as dd,
case WHEN d.warehouse_name ='1007华强店自营' then'1007/1019华强店'
WHEN d.warehouse_name ='1019联营华强店' then'1007/1019华强店'
ELSE d.warehouse_name END as'门店',
case when d.org_code='1019' then '1007/1019' 
WHEN d.org_code='1007' then '1007/1019' 
else d.org_code end  as '门店号',
count(distinct o.id) as co1,sum(d.amount)+sum(d.freight_amount) as co2
from mz_order o 
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no 
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no  
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id 
where date (o.paid_time) between DATE_ADD('{}', INTERVAL -6 DAY) and '{}'
and mcb.brand_cn_name in({})
and d.org_code  in ({})
group by date(o.paid_time),门店号
)a group by dd,门店号
    '''.format(get_date()[0], get_date()[0],get_date()[1],get_date()[4])
    
    #print(avg_7_sql)
    
    res_avg_7=data_fetcher(avg_7_sql)
    #print(res_avg_7)   
    
    ###历史最高销售额
    most_sale_sql='''SELECT dd ,门店号,MAX(co2) as '历史最高销售额' 
from (
select distinct date(o.paid_time),mcb.brand_cn_name as dd,
case WHEN d.warehouse_name ='1007华强店自营' then'1007/1019华强店'
WHEN d.warehouse_name ='1019联营华强店' then'1007/1019华强店'
ELSE d.warehouse_name END as'门店',
case when d.org_code='1019' then '1007/1019' 
WHEN d.org_code='1007' then '1007/1019' 
else d.org_code end  as '门店号',
count(distinct o.id) as co1, sum(d.amount)+sum(d.freight_amount) as co2
from mz_order o 
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no 
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no 
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id 
where date (o.paid_time) between '2017-5-22 00:00:00' and '{}'
and mcb.brand_cn_name in({})
and d.org_code  in ({})
group by sap_brand_name,门店号,date(o.paid_time)) s group by dd,门店号
    '''.format(get_date()[0], get_date()[1],get_date()[4])
    #print (most_sale_sql)
    
    res_most_sale=data_fetcher(most_sale_sql)
    #print(res_most_sale)
    
    ###最近30天最高销售额
    
    most_30_sale_sql='''
    SELECT dd ,门店号,MAX(co2) as '近30天最高销售额' from (
select distinct date(o.paid_time),mcb.brand_cn_name as dd,case WHEN d.warehouse_name ='1007华强店自营' then'1007/1019华强店'
WHEN d.warehouse_name ='1019联营华强店' then'1007/1019华强店'
ELSE d.warehouse_name END as'门店',
case when d.org_code='1019' then '1007/1019' 
WHEN d.org_code='1007' then '1007/1019' 
else d.org_code end  as '门店号',
count(distinct o.id) as co1, sum(d.amount)+sum(d.freight_amount) as co2
from mz_order o 
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no 
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no 
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id 
where date (o.paid_time) between DATE_ADD('{}', INTERVAL -29 DAY)  and '{}'
and mcb.brand_cn_name in({})
and d.org_code  in ({})
group by sap_brand_name,门店号,date(o.paid_time)) s group by dd,门店号
    '''.format(get_date()[0], get_date()[0],get_date()[1],get_date()[4])
    #print(most_30_sale_sql)
    
    res_most_30_sale=data_fetcher(most_30_sale_sql)
    #print(res_most_30_sale)

    # print(res_all_day)

    #合并表格
    # print(res_most_sale)
    # print(res_most_30_sale)
    dd1=pd.merge(res_most_sale,res_most_30_sale,on=['dd','门店号'],how='left')
    dd2=pd.merge(dd1,res_avg_30,on=['dd','门店号'],how='left')
    dd3=pd.merge(dd2,res_avg_7,on=['dd','门店号'],how='left')
    dd4=pd.merge(dd3,res_live_time,on=['dd','门店号'],how='left')
    dd5=pd.merge(dd4,res_all_day,on=['dd','门店号'],how='left')
    # dd5.to_csv('test01.csv')


    # ALL_DATA=(pd.concat([res_all_day,res_live_time,
    #                      res_avg_30,res_avg_7,res_most_sale,res_most_30_sale], axis=1))
    # # print(ALL_DATA.columns)
    # #print(ALL_DATA)
    #
    ALL_DATA1=pd.DataFrame(dd5,
                           columns=['直播时间','dd','门店', '单日总销售订单','单日总销售额(原价)','单日总销售额(实付)','直播时段销售订单','直播时段销售额（原价）','直播时段销售额（实付）','近30日平均销售额','近一周平均销售额','历史最高销售额','近30天最高销售额'])
    print(ALL_DATA1)
    ALL_DATA1.to_csv('当日汇总首页-门店.csv')
    # dd5.to_csv('./test.csv')

    #print (ALL_DATA.index.duplicated())
    
## 分门店 

def get_org_data():

    ##全国数据
    all_data1_sql='''
    select distinct date(o.paid_time),case when org_code in ('1007','1019') then '1007/1019' else org_code end as org_code1,warehouse_name,mcb.brand_cn_name,
count(distinct o.id)as'订单数',
sum(d.amount)+sum(d.freight_amount)  as  '订单金额',
sum(d.original_price*d.quantity)as '原价'
from mz_order o
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id
where DATE (o.paid_time)  = '{}'
and mcb.brand_cn_name in({})
group by mcb.brand_cn_name
    '''.format(get_date()[0], get_date()[1])
    #print(all_data1_sql)

    res_all_data1=data_fetcher(all_data1_sql)
    #print(res_all_data1)

    ### 直播时间段
    liv1_data_sql='''select distinct date(o.paid_time),case when org_code in ('1007','1019') then '1007/1019' else org_code end as org_code1,warehouse_name,mcb.brand_cn_name,
count(distinct o.id)as'订单数zb',
sum(d.amount)+sum(d.freight_amount)  as  '订单金额zb',
sum(d.original_price*d.quantity)as '原价zb'
from mz_order o
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id
where  o.paid_time BETWEEN '{}' and '{}'
and mcb.brand_cn_name in({})
group by mcb.brand_cn_name
    '''.format(get_date()[2], get_date()[3],get_date()[1])
    #print(liv1_data_sql)
    res_live1_data=data_fetcher(liv1_data_sql)
    #print(res_live1_data)

    ALL_DATA_ORG=(pd.concat([res_all_data1,res_live1_data], axis=1)).T
    #print(ALL_DATA_ORG)
    ALL_DATA_ORG.to_csv('详情全国.csv')


    ####分门店统计
    ###当日各门店销售
    liv_org_all_sql='''select distinct date(o.paid_time),case when org_code in ('1007','1019') then '1007/1019' else org_code end as org_code1,warehouse_name,mcb.brand_cn_name,
count(distinct o.id)as'订单数',
sum(d.amount)+sum(d.freight_amount)  as  '订单金额',
sum(d.original_price*d.quantity)as '原价'
from mz_order o
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id
where DATE (o.paid_time)  = '{}'
and mcb.brand_cn_name in({})
and d.org_code  in ({})
group by mcb.brand_cn_name,d.org_code
    '''.format(get_date()[0], get_date()[1],get_date()[4])

    res_org_data=data_fetcher(liv_org_all_sql)
    #print(res_org_data)
    #res_org_data.to_csv('各门店当天销售额.csv')

    live_org_sql='''select distinct date(o.paid_time) as '直播时间',case when org_code in ('1007','1019') then '1007/1019' else org_code end as
    org_code1,warehouse_name as '店铺zb',mcb.brand_cn_name  as '品牌名zb',
count(distinct o.id)as'订单数zb',
sum(d.amount)+sum(d.freight_amount)  as  '订单金额zb',
sum(d.original_price*d.quantity)as '原价zb'
from mz_order o
inner JOIN  mz_order_delivery_product d  on d.order_no =o .order_no
LEFT  JOIN  mz_product mp on mp.spu_no =d.spu_no
LEFT  join mz_common_brand mcb  on mcb.id =mp.brand_id
where  (o.paid_time)  BETWEEN '{}' and '{}'
and mcb.brand_cn_name in({})
and d.org_code  in ({})
group by mcb.brand_cn_name,d.org_code
    '''.format(get_date()[2], get_date()[3],get_date()[1],get_date()[4])
    #print(live_org_sql)

    res_live_org=data_fetcher(live_org_sql)
    #print(res_live_org)

    ALL_ZB_ORG=pd.merge(res_org_data,res_live_org,on='org_code1',how='left')
    #ALL_ZB_ORG.to_csv('aaa.csv')


    ALL_ZB_ORG1=pd.DataFrame(ALL_ZB_ORG,
                           columns=['org_code1', 'warehouse_name',
                                    '订单数','订单金额','原价','店铺zb','订单数zb','订单金额zb','原价zb']).T
    ALL_ZB_ORG1.to_csv('详情分门店.csv')
#     print('done '+get_date()[1])

if __name__ == '__main__':
   # print (get_date())
    get_alldata()
    get_org_data()
    



