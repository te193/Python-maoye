# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np 
import pandas as pd 
import pymysql 
import warnings
import datetime
warnings.filterwarnings('ignore')

#hmm = '''茂美：172.29.105.152  all_read  fda782eab1245981cf680e3708812e6c '''
#aaa = '''茂乐惠H5：       172.29.105.150 all_read       端口：3006           333109eb4fed6ae40018bd154581f4a2'''
def data_fetcher(stmt, con_type=1):
    '''
    con_type (int) default 1
    1 = 小程序
    2 = h5
    3 = CRM 
    '''
    try:
        if con_type == 1:
            con = pymysql.connect(host='172.29.105.158', 
                                  port=3306, 
                                  user='makeup_analyze',
                                  password='fda782eab1245981cf680e3708812e6c',
                                  database='mlh_core', charset='utf8')
            #con = pymysql.connect(host='172.29.105.150', 
             #                     port=3306, 
              #                    user='makeup_read',
               #                   password='BSexM3iTqL5JBTMXEUttk8rI5LJECo4n',
                #                  database='mlh_core', charset='utf8')
        elif con_type == 2:
            con = pymysql.connect(host='172.29.105.143',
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
        con.close()
        return data
    except Exception as e:
        print('Error: {}'.format(e))



x=input('月份：')
y=input('日期：')

s= f'2022-{x}-{y} 00:00:00'
s2=f'2022-{x}-{y} 23:59:59'


# 每日新会员数
new_member_count= '''
SELECT count(id) as '新会员人数' FROM mz_member 
WHERE  created_at  BETWEEN '{}' AND '{}'  
'''.format(s,s2)      

print(new_member_count)



#新会员加购物车数
new_member_cart_count='''
SELECT  count(DISTINCT member_id) as '新用户加购人数' FROM mz_cart WHERE  member_id in (
SELECT id FROM mz_member 
WHERE  created_at  BETWEEN '{}' AND '{}'  )
AND  created_at BETWEEN '{}' and '{}'  '''.format(s,s2,s,s2) 
#收藏用户
new_member_collection_count='''
SELECT count(DISTINCT member_id) as '新用户收藏人数' from  mz_collection WHERE member_id in (
SELECT id FROM mz_member 
WHERE  created_at  BETWEEN '{}' AND '{}')
AND  created_at BETWEEN '{}' and '{}'  '''.format(s,s2,s,s2) 
#新用户购买
new_member_buy_count='''
SELECT count(DISTINCT mo.member_id) as '新用户购买数',sum(modp.amount) as '销售额',
count(DISTINCT mo.order_no) as '订单数',sum(modp.quantity) as '销售件数',
sum(modp.amount)/count(DISTINCT mo.order_no) as '新用户客单价'
FROM mz_order mo 
INNER JOIN mz_order_delivery_product modp
ON mo.order_no=modp.order_no
WHERE mo.member_id  in (SELECT id FROM mz_member 
WHERE  created_at  BETWEEN '{}' AND '{}' ) 
and (mo.paid_time) BETWEEN '{}' AND '{}'
'''.format(s,s2,s,s2) 

##老会员加购人数 
old_member_cart_count='''SELECT  count(DISTINCT member_id) as '老用户加购人数' FROM mz_cart WHERE  member_id not in (
SELECT id FROM mz_member 
WHERE  created_at  BETWEEN '{}' AND '{}'  
)AND  created_at BETWEEN '{}' and '{}'  '''.format(s,s2,s,s2) 

####老会员收藏人数
old_member_collection_count='''SELECT count(DISTINCT member_id) as '老用户收藏人数' 
from  mz_collection WHERE member_id not in (
SELECT id FROM mz_member 
WHERE  created_at  BETWEEN '{}' AND '{}')
AND  created_at BETWEEN '{}' and '{}'  '''.format(s,s2,s,s2) 






# 老用户购买
old_member_buy_count='''
SELECT count(DISTINCT mo.member_id) as '老用户购买数',sum(modp.amount) as '老用户销售额',
count(DISTINCT mo.order_no) as '老用户订单数',sum(modp.quantity) as '老用户销售件数',
sum(modp.amount)/count(DISTINCT mo.order_no) as '老用户客单价'
FROM mz_order mo 
INNER JOIN mz_order_delivery_product modp
ON mo.order_no=modp.order_no
WHERE mo.member_id  not in (SELECT id FROM mz_member 
WHERE  created_at  BETWEEN '{}' AND '{}' ) 
and (mo.paid_time) BETWEEN '{}' AND '{}'
'''.format(s,s2,s,s2) 

# 新用户喜欢品牌
new_member_like='''
with tmp as(
SELECT modp.sap_brand_name  as '品牌名',count(DISTINCT modp.member_id) as '订单数'
FROM mz_order mo 
INNER JOIN mz_order_delivery_product modp
ON mo.order_no=modp.order_no
WHERE mo.member_id   in (SELECT id FROM mz_member 
WHERE  created_at  BETWEEN  '{}' and '{}' ) 
and (mo.paid_time) BETWEEN  '{}' and '{}'
GROUP BY sap_brand_name  )
SELECT 品牌名 as'新用户最喜欢品牌' ,订单数  FROM tmp
WHERE 订单数=(SELECT MAX(tmp.订单数)  from tmp)
'''.format(s,s2,s,s2) 
print(new_member_like)

#老用户品牌
old_member_like='''
with tmp as( 
SELECT modp.sap_brand_name  as '品牌名',count(DISTINCT modp.member_id) as '订单数'
FROM mz_order mo 
INNER JOIN mz_order_delivery_product modp
ON mo.order_no=modp.order_no
WHERE mo.member_id  not in (SELECT id FROM mz_member 
WHERE  created_at  BETWEEN '{}' AND '{}' ) 
and (mo.paid_time) BETWEEN '{}' AND '{}'
GROUP BY sap_brand_name  ) 
SELECT 品牌名 as'老用户最喜欢品牌' ,订单数  FROM tmp
WHERE 订单数=(SELECT MAX(tmp.订单数)  from tmp)
'''.format(s,s2,s,s2) 



        
new_member = data_fetcher(new_member_count)
new_cart=data_fetcher(new_member_cart_count)
new_collection=data_fetcher(new_member_collection_count)
new_buy=data_fetcher(new_member_buy_count)
old_buy=data_fetcher(old_member_buy_count)
new_like=data_fetcher(new_member_like)
old_like=data_fetcher(old_member_like)

##老会员加购人数 
old_member_cart =data_fetcher(old_member_cart_count)
####老会员收藏人数
old_member_collection =data_fetcher(old_member_collection_count)

#print (new_member)
print(type(new_member))
#print(new_cart)6



aa=(pd.concat([new_member,new_cart,new_collection,new_buy,old_member_cart,old_member_collection, old_buy,new_like,old_like], axis=1))
aa.to_csv('6.1.csv')
print('done! 新老会员购买分析')
