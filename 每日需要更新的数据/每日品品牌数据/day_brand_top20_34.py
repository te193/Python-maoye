# -*- coding: utf-8 -*-
"""
Created on Tue Nov 17 09:46:30 2020

@author: Hans
"""
import time
import pymysql
import pandas as pd
import datetime

from sqlalchemy import create_engine

from datetime import timedelta
import calendar

engine = create_engine(
    'mysql+pymysql://hans:Wanghan0503!!@rm-wz915qxh2q5gn10f1qo.mysql.rds.aliyuncs.com/hans?charset=utf8')


### 数据库连接
def data_fetcher(stmt, con_type=1):
    try:
        if con_type == 1:
            con = pymysql.connect(host='172.29.105.158',
                                  port=3306,
                                  user='makeup_analyze',
                                  password='fda782eab1245981cf680e3708812e6c',
                                  database='mlh_core', charset='utf8')
            # con = pymysql.connect(host='172.29.105.150',
            #                     port=3306,
            #                    user='makeup_read',
            #                   password='BSexM3iTqL5JBTMXEUttk8rI5LJECo4n',
            #                  database='mlh_core', charset='utf8')

        elif con_type == 2:
            con = pymysql.connect(host='172.29.105.93',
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

def get_nowtime():
    now_time = datetime.datetime.now()
    ##当天开始，当天结束
    today_start= str( datetime.date.today())+ ' 00:00:00'
    today_end = str( datetime.date.today())+ ' 23:59:59'
    yesterday_end = str((now_time - timedelta(days=1)).strftime('%Y-%m-%d'))+ ' 23:59:59' ##昨天结束
    yesterday_end2 = now_time - timedelta(days=1)
    ##去年的昨天结束
    las_yar = str (now_time.year-1)  #2019nian
    last_year_yesterday_end= las_yar + '-' + str(yesterday_end2.month) + '-' + str(yesterday_end2.day) + ' 23:59:59'
    ##前30天开始
    offset_30 = datetime.timedelta(-31)
    last_day_30_sart = str((now_time + offset_30).strftime('%Y-%m-%d')) + ' 00:00:00'
    ##当月开始
    this_month_start = str( datetime.datetime(now_time.year, now_time.month, 1).strftime('%Y-%m-%d'))+ ' 00:00:00'
    return (today_start,today_end,yesterday_end,last_year_yesterday_end,last_day_30_sart,this_month_start)



def get_tab2_data():
    ### 小程序各品牌销售额
    xcx_tab2_sql=f'''SELECT  distinct case when modp.sap_brand_name='sk-ii' then 'SKII'
    when modp.sap_brand_name='汤姆&middot;福特' then '汤姆福特'
	when modp.sap_brand_name='祖马龙' then '祖玛珑'
    when modp.sap_brand_name='the history of whoo' then '后'
    when modp.sap_brand_name='皇后的秘诀' then '后'
    when modp.sap_brand_name='Make up forever' then '玫珂菲'
    when modp.sap_brand_name='GUCCI' then '古驰'
    when modp.sap_brand_name='Burberry' then '博柏利'
    ELSE modp.sap_brand_name  end as '品牌', 
    sum(  modp.amount )  as '实付',	
  DATE_FORMAT(mo.paid_time,'%Y-%m-%d')  as'日期' 
    FROM mz_order mo 
    INNER JOIN mz_order_delivery_product modp 
    ON mo.order_no = modp.order_no 
    WHERE (mo.paid_time) BETWEEN '2022-{x}-{y} 00:00:00' and '2022-{x}-{y} 23:59:59'
    and modp.sap_brand_name  in 
('兰蔻','赫莲娜','科颜氏','修丽可','乔治阿玛尼','圣罗兰','植村秀','碧欧泉','欧珑','祖马龙','朵梵','玫珂菲', 'Make up forever','怡丽丝尔','娇韵诗','希思黎','博柏利','古驰',
'海蓝之谜','雅诗兰黛','悦木之源','迪奥','娇兰','纪梵希','贝玲妃','资生堂','茵肤莎','SKII' ,'sk-ii','玉兰油','黛珂','珂芙缦','欧莱雅','理肤泉','薇姿','欧珀莱','麦吉丽','雅漾','佰草集','欧舒丹','施丹兰','毛戈平',
'汤姆&middot;福特','魅可','倩碧','芭比波朗','馥蕾诗','肌肤之钥','娜斯','茱莉蔻','雪花秀','伊丽莎白雅顿','雪肌精','后','the history of whoo','皇后的秘诀', '苏秘','欧蕙','宝丽','菲洛嘉','奥伦纳素','兰芝','芳珂'
,'玑妍之光','Burberry','GUCCI','AHAVA'
)
    GROUP BY 日期, 
    modp.sap_brand_name 
  UNION  all 
SELECT   '惠聚平台' as'品牌' , SUM(order_amount+discount_amount) as '实付' , DATE_FORMAT(paid_time,'%Y-%m-%d')  as'日期'
FROM mz_order 
    WHERE DATE(paid_time) BETWEEN '2022-{x}-{y} 00:00:00' and '2022-{x}-{y} 23:59:59' 
AND client='huiju'
    '''
       # .format(get_nowtime()[2], get_nowtime()[1])
    
    xcx_tab2_data=data_fetcher(xcx_tab2_sql)
    print(xcx_tab2_sql)
    
    ### H5 各品牌销售额
    H5_tab2_sql=f'''select distinct case when p.sap_BrandCname='sk-ii' then 'SKII'
    WHEN p.sap_BrandCname ='祖马龙' then '祖玛珑'
    WHEN p.sap_BrandCname ='皇后的秘诀' then '后'
    WHEN p.sap_BrandCname ='Make up forever' then '玫珂菲'
    WHEN p.sap_BrandCname ='the history of whoo' then '后'
    when p.sap_BrandCname='GUCCI' then '古驰'
    when p.sap_BrandCname='Burberry' then '博柏利'
     else p.sap_BrandCname end as '品牌',
   sum(p.amount) as '实付',DATE_FORMAT(from_unixtime(o.paid_time),'%Y-%m-%d') as '日期'
    from mao_order o ,mao_order_product p
    where p.order_id=o.id
    and from_unixtime(o.paid_time) BETWEEN  '2022-{x}-{y} 00:00:00' and '2022-{x}-{y} 23:59:59'
AND p.sap_BrandCname in 
('兰蔻','赫莲娜','科颜氏','修丽可','乔治阿玛尼','圣罗兰','植村秀','碧欧泉','欧珑','祖玛珑','朵梵','玫珂菲', 'Make up forever','怡丽丝尔','娇韵诗','希思黎','博柏利','古驰',
'海蓝之谜','雅诗兰黛','悦木之源','迪奥','娇兰','纪梵希','贝玲妃','资生堂','茵肤莎','SKII' ,'sk-ii','玉兰油','黛珂','珂芙缦','欧莱雅','理肤泉','薇姿','欧珀莱','麦吉丽','雅漾','佰草集','欧舒丹','施丹兰','毛戈平',
'汤姆&middot;福特','魅可','倩碧','芭比波朗','馥蕾诗','肌肤之钥','娜斯','茱莉蔻','雪花秀','伊丽莎白雅顿','雪肌精','后','the history of whoo','皇后的秘诀', '苏秘','欧蕙','宝丽','菲洛嘉','奥伦纳素','兰芝','芳珂',
'玑妍之光','Burberry','GUCCI','AHAVA'
)
    group by 日期,品牌
    ORDER BY  日期,实付 DESC
     '''
        #.format(get_nowtime()[2], get_nowtime()[1])
     
    H5_tab2_data=data_fetcher(H5_tab2_sql,con_type=2)
    
    #
    Tab2_data=(pd.concat([xcx_tab2_data,H5_tab2_data], axis=0))
    #Tab2_data= pd.DataFrame(Tab2_data, columns=['品牌', '实付','日期'])
    Tab2_data= pd.DataFrame(Tab2_data, columns=['日期','品牌', '实付'])
    
    ###品牌销售额排序
    Tab2_DATA  =Tab2_data.groupby(['日期','品牌']).sum().sort_values(by="实付" , ascending=False)

    
    Tab2_DATA.to_csv('各品牌销售数据（实付排序）.csv')
    print( f'done 各品牌销售2022-{x}-{y}')

if __name__ == "__main__":
    get_tab2_data()

