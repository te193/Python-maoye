import pymysql
import pandas as pd
import warnings
from sqlalchemy import create_engine
from Sql.SqlMoudle import SqlMoudle
from Sql.qfsql import qfsql
qf1=SqlMoudle(user='root',password='1234',database='mlh_data')
conn = create_engine('mysql+pymysql://root:1234@localhost:3306/mlh_data?charset=utf8')
qf2=qfsql()
warnings.filterwarnings('ignore')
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
    data1 = pd.read_csv('./data/商品明细表/商品明细.xlsx', engine='python', encoding='gbk')
    data_visit = data1[['spu编码', '商品页浏览pv','商品页浏览uv','曝光pv']]

    data1.drop('SPU_ID',axis=1,inplace=True)
    data1.fillna(0,inplace=True)
    data1.columns=['order_no','member_id','org_code','org_name','brand_name','product_name',
                   'spu_no','sku_no','sku_info','old_price','amount','quantity','sap_Ean11',
                   'third_cat','second_cat','first_cat','paid_time','paid_date','paid_hour',
                   'paid_minute','paid_second','goodsdetail_pv','goodsdetail_uv']
    data1.to_sql('product_cat_brand_org_data',con=conn,if_exists='append',index=False)
