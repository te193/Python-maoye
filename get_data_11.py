import pandas as pd
import warnings
import threading
import requests
import datetime
import pymysql
from sqlalchemy import create_engine
from Sql.qfsql import qfsql

# 定义时间
dt=datetime.datetime.now().date()
# 当前时间的前一天
date=dt+datetime.timedelta(-1)
# 拼接年月日
if date.month<10:
    if date.day<10:
        date1 = str(date.year) + '0' + str(date.month) + '0'+str(date.day)
    else:
        date1 = str(date.year) + '0' + str(date.month) + str(date.day)
else:
    if date.day < 10:
        date1 = str(date.year) + str(date.month) + '0' + str(date.day)
    else:
        date1 = str(date.year) + str(date.month) + str(date.day)

# 定义数据库连接游标
conn = create_engine('mysql+pymysql://hanswang:J5fj72ImdbfKtjB8nl1BnvWJE8W3Wq@rm-bp1v5ihz793i9h1391o.mysql.rds.aliyuncs.com:3306/mlh_data?charset=utf8')
qf2 = qfsql()
warnings.filterwarnings('ignore')

# 爬虫获取商品访问数据
headers={
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.159 Safari/537.36',
    'cookie': '_ga=GA1.2.1842865736.1631779417; _gcl_au=1.1.2004190671.1631779418; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%223bff6bbe8920f19f5cde0dd067bf6f95%40devS%22%2C%22first_id%22%3A%22%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E8%87%AA%E7%84%B6%E6%90%9C%E7%B4%A2%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC%22%2C%22%24latest_referrer%22%3A%22https%3A%2F%2Fwww.baidu.com%2Flink%22%2C%22%24latest_utm_medium%22%3A%22cpd%22%7D%2C%22%24device_id%22%3A%2217beda1eaf8bc8-0ee4fcc46ff007-c343365-2073600-17beda1eaf9c5d%22%7D; pc-bi-server=2917c3f8-7019-4b77-b930-05073cc229c2; pc-bi-server.sig=hJYIyicm5O40n4Foft17tSUlLrY'
}
url1=f'https://youshu.tencent.com/dc/api/api/products/export?beginTime={date1}&endTime={date1}&from=1&size=2000000&skuCatName=&orderByColumn=payAmt&orderByType=desc'
respons=requests.get(url1,headers=headers,verify=False)
con=respons.content
# 本地化数据
with open(f'./data/data01/data-{date}.xlsx','wb') as f:
    f.write(con)

# 重写线程方法，获得线程中的返回值
class MyThread(threading.Thread):
    def __init__(self, func, args=()):
        super(MyThread, self).__init__()
        self.func = func
        self.args = args
    # 重写run方法
    def run(self):
        self.result = self.func(*self.args)  # 在执行函数的同时，把结果赋值给result,
        # 然后通过get_result函数获取返回的结果
    # 重写get_result方法
    def get_result(self):
        try:
            return self.result
        except Exception as e:
            return None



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
# 封装获取小程序单品数据方法
def get_product_data_xiao():
    sql_product_xiao = f'''
    select 
    modp.order_no,
    mo.member_id,
    case when modp.org_code='1019' then '1007/1019' 
    WHEN modp.org_code='1007' then '1007/1019' 
    else modp.org_code end  as '门店号',
    case WHEN modp.warehouse_name ='1007华强店自营' then'1007/1019华强店'
    WHEN modp.warehouse_name ='1019联营华强店' then'1007/1019华强店'
    ELSE modp.warehouse_name END as'门店',  
    case when modp.sap_brand_name='sk-ii' then 'SKII' 
    when modp.sap_brand_name='汤姆&middot;福特' then '汤姆福特'
    when modp.sap_brand_name='茵芙莎' then '茵肤莎' 
    ELSE modp.sap_brand_name  end as '品牌名',
    modp.product_name,
    modp.spu_no,
    modp.sku_no,
    modp.sku_info, 
    modp.original_price*modp.quantity as '产品原价',
    modp.amount as '产品实付', 
    modp.quantity as '购买数量' ,
    modp.sap_Ean11 ,
    mpc1.title  as'三级分类',  
    ifnull (mpc2.title,mpc1.title ) as'二级分类' , 
    ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'一级分类',
    mo.paid_time ,
    date(mo.paid_time) as 'paid_date',
    hour(mo.paid_time) as 'paid_hour',
    minute(mo.paid_time) as 'paid_minute',
    second(mo.paid_time) as 'paid_second'
    from mz_order mo 
    left join mz_order_delivery_product modp on mo.order_no=modp.order_no
    left join mz_product mp on mp.spu_no=modp.spu_no
    left join mz_product_category mpc1 on mpc1.id=mp.cat_id
    left join mz_product_category mpc2 on mpc2.id=mpc1.pid
    left join mz_product_category mpc3 on mpc3.id=mpc2.pid
    where date(mo.paid_time) between '{date}' and '{date}' 
    and modp.sap_Ean11!=' '
    and modp.sap_Ean11!='10031'
    '''
    data_product_xiao = data_fetcher(sql_product_xiao)
    return data_product_xiao
# 封装获取h5小程序单品数据方法
def get_product_data_h5():
    sql_prosuct_h5 = f'''
    select 
    mo.order_no,
    mo.member_id,
    case when mo.sap_shop_id='1019' then '1007/1019' 
    WHEN mo.sap_shop_id='1007' then '1007/1019' 
    else mo.sap_shop_id end  as '门店号',
    case WHEN ms.name ='华强北店-人气精选' then'1007/1019华强店'  
    ELSE  ms.name END as'门店', 
    case when mop.brand_name='SK-II' then 'SKII' 
    when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
    when mop.brand_name='茵芙莎' then '茵肤莎' 
    ELSE mop.brand_name  end as '品牌名',
    mop.product_name,
    mop.spu_code as 'spu_no',
    mop.sku_code as 'sku_no',
    mop.spec_info as 'sku_info',
    mop.old_price*mo.quantity as '产品原价',
    mop.amount as '产品实付',
    mop.quantity as '购买数量',
    mop.sap_Ean11,
    mpc1.title  as'三级分类',  
    ifnull (mpc2.title,mpc1.title ) as'二级分类' , 
    ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'一级分类',
    from_unixtime(mo.paid_time) as 'paid_time',
    date(from_unixtime(mo.paid_time)) as 'paid_date',
    hour(from_unixtime(mo.paid_time)) as 'paid_hour',
    minute(from_unixtime(mo.paid_time)) as 'paid_minute',
    second(from_unixtime(mo.paid_time)) as 'paid_second'
    from 
    mao_order mo left join mao_order_product mop on mo.id=mop.order_id
    left join mao_shop ms on ms.id=mo.shop_id
    left join mao_product_category mpc1 on mpc1.id=mop.cat_id
    left join mao_product_category mpc2 on mpc2.id=mpc1.pid
    left join mao_product_category mpc3 on mpc3.id=mpc2.pid
    where date(from_unixtime(mo.paid_time)) between '{date}' and '{date}' 
    and mop.order_id is not null
    and mop.sap_Ean11!='';
    '''
    data_product_h5 = data_fetcher(sql_prosuct_h5,con_type=2)
    return data_product_h5

# 保存单品数据到数据库
def save_data_product():
    # 开启线程同时查询数据
    t1 = MyThread(get_product_data_xiao)
    t2=MyThread(get_product_data_xiao)
    t1.start()
    t2.start()
    t1.join()
    # 获取查询到的数据
    data_product_xiao=t1.get_result()
    t2.join()
    data_product_h5=t2.get_result()
    # 将h5和小程序查询到的数据进行拼接处理
    data_con = pd.concat((data_product_xiao, data_product_h5), axis=0)
    # 读取本地的商品详情数据
    data1 = pd.read_excel(f'./data/data01/data-{date}.xlsx', encoding='utf8')
    # 取出所需数据
    data_visit = data1[['spu编码', '商品页浏览pv', '商品页浏览uv', '曝光pv']]
    # 进行数据合并
    data_merge = pd.merge(data_con, data_visit, left_on='spu_no', right_on='spu编码', how='left')
    # 删除不必要的列
    data_merge.drop('spu编码', axis=1, inplace=True)
    # 填充空值
    data_merge.fillna(0, inplace=True)
    # 对列进行重命名操作
    data_merge.columns = ['order_no', 'member_id', 'org_code', 'org_name', 'brand_name', 'product_name','spu_no', 'sku_no', 'sku_info', 'old_price', 'amount', 'quantity', 'sap_Ean11',
                     'third_cat', 'second_cat', 'first_cat', 'paid_time', 'paid_date', 'paid_hour','paid_minute', 'paid_second', 'goodsdetail_pv', 'goodsdetail_uv','visit_uv']
    # print(data_merge.head(10))
    # 保存到数据库
    data_merge.to_sql('product_cat_brand_org_data', con=conn, if_exists='append', index=False)

# 获取新增会员数据（小程序）
def get_data_member():
    sql1=f'''
    select 
    id as 'member_id',
    mobile,
    member_no,
    myt_id,
    created_at,
    date(created_at) as 'creat_date',
    hour(created_at) as 'creat_hour',
    minute(created_at) as 'creat_minute',
    second(created_at) as 'creat_second'
    from mz_member where date(created_at) between '{date}' and '{date}';
    '''
    data_member=data_fetcher(sql1)
    # print(data_member.head(10))
    data_member.to_sql('member_data',con=conn,if_exists='append',index=False)

if __name__ == '__main__':
    # 调用方法
    save_data_product()
    get_data_member()
