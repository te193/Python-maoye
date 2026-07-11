# import datetime
# import time
# now = datetime.datetime.now()
# print(now.month)
#
#
# now_time = time.strftime('%Y-%m-%d',time.localtime())
#
# month = now_time.split('-')[1][1]
# print(month)


import pandas as pd
import pymysql
import warnings
import requests
import pymysql
from sqlalchemy import create_engine

warnings.filterwarnings('ignore')

hmm = '''茂美：172.29.105.152  all_read  fda782eab1245981cf680e3708812e6c '''
h5 = '''172.29.105.150 all_read 333109eb4fed6ae40018bd154581f4a2'''

engine = create_engine(
    'mysql+pymysql://mlh_analyse:s7l7jqX9MT6F9ROpwQyOIDn0YvbZQnPB@172.29.105.44:3306/mlh_?charset=utf8')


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
    date = pd.read_excel("/Hans/Big_brand/date202109.xls", converters={"优惠券编号": str})  # ['sup'].values.tolist()
    SQLResult = engine.execute(f"TRUNCATE TABLE `big_brand_trial_202109`;")
    # print(date['sup'])
    s = date['sup'].count()
    print(s)
    for i in range(s):
        new_prducts_sql = '''SELECT  a.* ,b.* FROM 
(SELECT   '{}' as '活动时间', '{}' as '核销时间', mop.brand_name as'品牌',mop.spu_no,mop.item_no as '货号',
 mop.product_name as '产品名称',mop.sku_image,'' as '小样详情', COUNT(DISTINCT mop.order_no)as'订单数' ,count(DISTINCT mop.member_id) as'用户数' 
FROM  mz_order mo  ,mz_order_product mop  where mo.order_no =mop.order_no 
AND  DATE ( mo.paid_time)  BETWEEN '{}' and '{}'
AND  mop.spu_no ='{}')  a
inner join
(SELECT mmc.coupon_code as'优惠券编号',mmc.coupon_name as'优惠名称','{}'as '玩法id',count(o.order_no) as '优惠券核销张数'
 FROM mz_member_coupon  mmc ,mz_order o WHERE 
coupon_code in ('{}')
and mmc.use_time is true AND mmc.use_order_id!=0 and mmc.use_order_id=o.id) b 

    '''.format(date["活动时间"][i], date["核销时间"][i], date["开始时间"][i], date["结束时间"][i], date["sup"][i], date["玩法id"][i],
               date["优惠券编号"][i])

        # print (new_prducts_sql)
        new_date1 = data_fetcher(new_prducts_sql)
        # print (new_prducts_sql)
        # datea.append(new_date1)
        pd.io.sql.to_sql(new_date1, 'big_brand_trial_202109', con=engine, schema='mlh_', if_exists='append')


if __name__ == '__main__':
    get_date()











