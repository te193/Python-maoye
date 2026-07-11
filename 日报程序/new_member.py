

import pandas as pd
import numpy as np 
import pandas as pd 
import pymysql 
import warnings
import datetime
warnings.filterwarnings('ignore')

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

def get_data_newmember(s1):

    # 每日新会员数
    new_member_count= '''
    SELECT count(id) as '新会员人数' FROM mz_member 
    WHERE  date(created_at)  BETWEEN '{}' AND '{}'  
    '''.format(s1,s1)

    #新会员加购物车数
    new_member_cart_count='''
    SELECT  count(DISTINCT member_id) as '新用户加购人数' FROM mz_cart WHERE  member_id in (
    SELECT id FROM mz_member 
    WHERE  date(created_at)  BETWEEN '{}' AND '{}'  )
    AND  date(created_at) BETWEEN '{}' and '{}'  '''.format(s1,s1,s1,s1)
    #收藏用户
    new_member_collection_count='''
    SELECT count(DISTINCT member_id) as '新用户收藏人数' from  mz_collection WHERE member_id in (
    SELECT id FROM mz_member 
    WHERE  date(created_at)  BETWEEN '{}' AND '{}')
    AND  date(created_at) BETWEEN '{}' and '{}'  '''.format(s1,s1,s1,s1)
    #新用户购买
    new_member_buy_count='''
    SELECT count(DISTINCT mo.member_id) as '新用户购买数',sum(modp.amount) as '销售额',
    count(DISTINCT mo.order_no) as '订单数',sum(modp.quantity) as '销售件数',
    sum(modp.amount)/count(DISTINCT mo.order_no) as '新用户客单价'
    FROM mz_order mo 
    INNER JOIN mz_order_delivery_product modp
    ON mo.order_no=modp.order_no
    WHERE mo.member_id  in (SELECT id FROM mz_member 
    WHERE  date(created_at)  BETWEEN '{}' AND '{}' ) 
    and date(mo.paid_time) BETWEEN '{}' AND '{}'
    '''.format(s1,s1,s1,s1)

    ##老会员加购人数
    old_member_cart_count='''SELECT  count(DISTINCT member_id) as '老用户加购人数' FROM mz_cart WHERE  member_id not in (
    SELECT id FROM mz_member 
    WHERE  date(created_at)  BETWEEN '{}' AND '{}'  
    )AND  date(created_at) BETWEEN '{}' and '{}'  '''.format(s1,s1,s1,s1)

    ####老会员收藏人数
    old_member_collection_count='''SELECT count(DISTINCT member_id) as '老用户收藏人数' 
    from  mz_collection WHERE member_id not in (
    SELECT id FROM mz_member 
    WHERE  date(created_at)  BETWEEN '{}' AND '{}')
    AND  date(created_at) BETWEEN '{}' and '{}'  '''.format(s1,s1,s1,s1)

    # 老用户购买
    old_member_buy_count='''
    SELECT count(DISTINCT mo.member_id) as '老用户购买数',sum(modp.amount) as '老用户销售额',
    count(DISTINCT mo.order_no) as '老用户订单数',sum(modp.quantity) as '老用户销售件数',
    sum(modp.amount)/count(DISTINCT mo.order_no) as '老用户客单价'
    FROM mz_order mo 
    INNER JOIN mz_order_delivery_product modp
    ON mo.order_no=modp.order_no
    WHERE mo.member_id  not in (SELECT id FROM mz_member 
    WHERE  date(created_at)  BETWEEN '{}' AND '{}' ) 
    and date(mo.paid_time) BETWEEN '{}' AND '{}'
    '''.format(s1,s1,s1,s1)

    # 新用户喜欢品牌
    new_member_like='''
    with tmp as(
    SELECT modp.sap_brand_name  as '品牌名',count(DISTINCT modp.member_id) as '订单数'
    FROM mz_order mo 
    INNER JOIN mz_order_delivery_product modp
    ON mo.order_no=modp.order_no
    WHERE mo.member_id   in (SELECT id FROM mz_member 
    WHERE  date(created_at)  BETWEEN  '{}' and '{}' ) 
    and date(mo.paid_time) BETWEEN  '{}' and '{}'
    GROUP BY sap_brand_name  )
    SELECT 品牌名 as'新用户最喜欢品牌' ,订单数  FROM tmp
    WHERE 订单数=(SELECT MAX(tmp.订单数)  from tmp)
    '''.format(s1,s1,s1,s1)

    #老用户品牌
    old_member_like='''
    with tmp as( 
    SELECT modp.sap_brand_name  as '品牌名',count(DISTINCT modp.member_id) as '订单数'
    FROM mz_order mo 
    INNER JOIN mz_order_delivery_product modp
    ON mo.order_no=modp.order_no
    WHERE mo.member_id  not in (SELECT id FROM mz_member 
    WHERE date(created_at)  BETWEEN '{}' AND '{}' ) 
    and date(mo.paid_time) BETWEEN '{}' AND '{}'
    GROUP BY sap_brand_name  ) 
    SELECT 品牌名 as'老用户最喜欢品牌' ,订单数  FROM tmp
    WHERE 订单数=(SELECT MAX(tmp.订单数)  from tmp)
    '''.format(s1,s1,s1,s1)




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

    aa=(pd.concat((new_member,new_cart,new_collection,new_buy,old_member_cart,old_member_collection, old_buy,new_like,old_like), axis=1))
    aa['conversion']=aa['新用户购买数']/aa['新会员人数']
    aa['amount']=aa['销售额']/(aa['老用户销售额']+aa['销售额'])
    aa['created_at']=s1
    # aa.to_csv('6.1.csv')
    # print('done! 新老会员购买分析')
    return aa

# if __name__ == '__main__':
#     print(get_data_newmember('2022-1-13'))