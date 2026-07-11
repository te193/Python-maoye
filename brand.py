import pymysql
import pandas as pd
import time
import numpy as np
import datetime
from sqlalchemy import create_engine
### 数据库连接
def data_fetcher(stmt, con_type=1):
    try:
        if con_type == 1:
            con = pymysql.connect(host='172.29.105.158',
                                  port=3306,
                                  user='makeup_analyze',
                                  password='fda782eab1245981cf680e3708812e6c',
                                  database='mlh_core', charset='utf8')

        elif con_type == 2:
            con = pymysql.connect(host='172.29.105.143',
                                  port=3306,
                                  user='mlh_read',
                                  password='5pw7t5pd1qxtloix3wps7h4nrcthgkfr',
                                  database='maolehui',
                                  charset='utf8')
        elif con_type == 3:
            con = pymysql.connect(host='172.29.105.44',
                                  port=3306,
                                  user='mlh_analyse',
                                  password='s7l7jqX9MT6F9ROpwQyOIDn0YvbZQnPB',
                                  database='mlh_', charset='utf8')
        else:
            print('Please type in the right connection type(1,2,3)!')
            return None
        data = pd.read_sql(stmt, con)
        con.close()
        return data
    except Exception as e:
        print('Error: {}'.format(e))

engine = create_engine(
    'mysql+pymysql://mlh_analyse:s7l7jqX9MT6F9ROpwQyOIDn0YvbZQnPB@172.29.105.44:3306/mlh_?charset=utf8')

def get_nowtime(beforeOfDay=1):
        today = datetime.datetime.now()
        # 计算偏移量
        offset = datetime.timedelta(days=-beforeOfDay)
        # 获取想要的日期的时间
        re_date = (today + offset).strftime('%Y-%m-%d')
        return re_date


def get_shop_brand_data():
    xcx_shop_brand_sql='''SELECT DATE_FORMAT(mo.paid_time,'%Y-%m-%d')  as'paid_time' , case when modp.org_code='1019' then '1007/1019' 
		WHEN modp.org_code='1007' then '1007/1019' 
else modp.org_code end  as 'org_code',
case WHEN modp.warehouse_name ='1007华强店自营' then'1007/1019华强店'
			WHEN modp.warehouse_name ='1019联营华强店' then'1007/1019华强店'
ELSE modp.warehouse_name END as'warehouse_name',	
case when modp.sap_brand_name='sk-ii' then 'SKII' 
when modp.sap_brand_name='汤姆&middot;福特' then '汤姆福特'
when modp.sap_brand_name='Make up forever' then '玫珂菲' 
when modp.sap_brand_name='MAKE UP FOR EVER' then '玫珂菲'  
else modp.sap_brand_name end as 'sap_brand_name',
         ROUND(sum(modp.original_price * modp.quantity) ,0) as 'original_price',
    ROUND( sum( modp.amount) ,0) as 'amount' , 
        ROUND (SUM(modp.quantity),0) as 'quantity',
        COUNT(DISTINCT mo.order_no) as 'order_count',
        COUNT(DISTINCT CASE WHEN modp.delivery_type = 2 THEN modp.order_no END) as 'exp_order_count',
        COUNT(DISTINCT CASE WHEN modp.delivery_type = 1 THEN modp.order_no END) as 'self_order_count'
        FROM mz_order mo
        INNER JOIN mz_order_delivery_product modp
        ON mo.order_no = modp.order_no
        WHERE date( mo.paid_time) ='{}'
        and modp.org_code  !=0
GROUP BY paid_time,org_code ,sap_brand_name
    '''.format(get_nowtime())
    #print(xcx_shop_brand_sql)
    H5_shop_brand_sql='''SELECT DATE_FORMAT(FROM_UNIXTIME(mo.paid_time),'%Y-%m-%d')  as'paid_time', 
    case when mo.sap_shop_id='1019' then '1007/1019' WHEN mo.sap_shop_id='1007' then '1007/1019' 
else mo.sap_shop_id end  as 'org_code',
case WHEN ms.name ='茂业天地华强北店' then'1007/1019华强店'	ELSE  ms.name END as'warehouse_name',	
case when mop.brand_name='后' then 'the history of whoo'  
when mop.brand_name='SK-II' then 'SKII'
when mop.brand_name='Make up forever' then '玫珂菲' 
when mop.brand_name='MAKE UP FOR EVER' then '玫珂菲'  
when mop.brand_name='皇后的秘诀' then 'the history of whoo'
ELSE mop.brand_name  END as 'sap_brand_name',
 SUM(mop.old_price * mop.quantity) as 'original_price',
SUM(mop.amount) as'amount', sum(mop.quantity) as'quantity'  ,COUNT(distinct mo.out_trade_no) as 'order_count',
count(distinct (case when mo.delivery_type in ('1','2','3') then mo.out_trade_no end))as'exp_order_count',
count(distinct (case when mo.delivery_type=4 then mo.out_trade_no end)) as 'self_order_count'
FROM mao_order mo 
INNER JOIN mao_order_product mop 
ON mo.id = mop.order_id 
INNER JOIN mao_shop ms 
ON mo.shop_id = ms.id 
WHERE mop.cat_id IN 
(SELECT distinct mpc1.id
FROM mao_product_category mpc1 
LEFT JOIN mao_product_category mpc2 
ON mpc1.pid = mpc2.id 
LEFT JOIN mao_product_category mpc3 
ON mpc2.pid = mpc3.id 
WHERE mpc3.id = 213
)
AND date (FROM_UNIXTIME(mo.paid_time))= '{}'
GROUP BY  paid_time,org_code,sap_brand_name
    ''' .format(get_nowtime())
    
    #print(H5_shop_brand_sql)
    xcx_shop_brand_data=data_fetcher(xcx_shop_brand_sql)
    H5_shop_brand_data= data_fetcher(H5_shop_brand_sql,con_type=2)

    Shop_brand_data = (pd.concat([xcx_shop_brand_data, H5_shop_brand_data], axis=0))
    #Shop_brand_data.to_csv('各门店各品牌销售数据.csv')
    Shop_brand_data2 = Shop_brand_data.groupby(['paid_time','org_code','sap_brand_name']).sum()
            
    Shop_brand_data2.to_csv("/Hans/brand/date.csv")
    
    date_md= pd.read_csv("/Hans/brand/md.csv",encoding='gb18030')
    #print(date_md)
    
    Shop_brand_data3= pd.read_csv("/Hans/brand/date.csv")
    
    Shop_brand_data4=pd.merge(Shop_brand_data3,date_md,how='left',on='org_code').sort_values(by=['paid_time','org_code','sap_brand_name'], ascending=False)
    
    
    #Shop_brand_data4.to_csv('各门店各品牌销售数据3.csv',index=False)
    
    #SQLResult = engine.execute(f"TRUNCATE TABLE `brand_sales_data`;")
    pd.io.sql.to_sql(Shop_brand_data4, 'brand_sales_data', con=engine, schema='mlh_', if_exists='append')
    engine.dispose()

    print("done")

if __name__ == "__main__":
    get_shop_brand_data()
    
    get_nowtime()
