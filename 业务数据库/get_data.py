import pymysql
import pandas as pd
import warnings
from threading import Thread
from sqlalchemy import create_engine
from Sql.SqlMoudle import SqlMoudle
# from Sql.qfsql import qfsql

qf1 = SqlMoudle(user='root', password='1234', database='mlh_data')
# conn = create_engine('mysql+pymysql://root:1234@localhost:3306/mlh_data?charset=utf8')
conn = create_engine('mysql+pymysql://hanswang:J5fj72ImdbfKtjB8nl1BnvWJE8W3Wq@rm-bp1v5ihz793i9h1391o.mysql.rds.aliyuncs.com:3306/mlh_data?charset=utf8')
# qf2 = qfsql()
warnings.filterwarnings('ignore')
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

def get_product_data():
    sql_product_xiao = '''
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
    where date(mo.paid_time) between '2021-9-28' and '2021-9-28' 
    and modp.sap_Ean11!=' '
    and modp.sap_Ean11!='10031'
    '''

    sql_prosuct_h5 = '''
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
    where date(from_unixtime(mo.paid_time)) between '2021-9-28' and '2021-9-28' 
    and mop.order_id is not null
    and mop.sap_Ean11!='';
    '''
    data_product_xiao = data_fetcher(sql_product_xiao)
    data_product_h5 = data_fetcher(sql_prosuct_h5)
    return data_product_xiao
    # data_con = pd.concat((data_product_xiao, data_product_h5), axis=0)
    # data1 = pd.read_excel('./data/商品明细表/商品明细.xlsx', encoding='utf8')
    # data_visit = data1[['spu编码', '商品页浏览pv', '商品页浏览uv', '曝光pv']]
    # data_merge = pd.merge(data_con, data_visit, left_on='spu_no', right_on='spu编码', how='left')
    # data_merge.drop('spu编码', axis=1, inplace=True)
    # data_merge.fillna(0, inplace=True)
    # data_merge.columns = ['order_no', 'member_id', 'org_code', 'org_name', 'brand_name', 'product_name',
    #                  'spu_no', 'sku_no', 'sku_info', 'old_price', 'amount', 'quantity', 'sap_Ean11',
    #                  'third_cat', 'second_cat', 'first_cat', 'paid_time', 'paid_date', 'paid_hour',
    #                  'paid_minute', 'paid_second', 'goodsdetail_pv', 'goodsdetail_uv','visit_uv']
    # print(data_merge.columns)
    # # data_merge=data_merge.iloc[:10,:]
    # data_merge.to_sql('product_cat_brand_org_data', con=conn, if_exists='append', index=False)

def get_data_member():
    sql1='''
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
    from mz_member where date(created_at) between '2021-9-28' and '2021-9-28';
    '''
    data_member=data_fetcher(sql1)
    data_member.to_sql('member_data',con=conn,if_exists='append',index=False)

if __name__ == '__main__':
    print(get_product_data())
    # get_data_member()