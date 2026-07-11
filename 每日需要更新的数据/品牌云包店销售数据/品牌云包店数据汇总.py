import pandas as pd
import numpy as np
import warnings
import re
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')
qf=qfsql()

def get_data(x,y,):
    sql_xiao=f'''
    select
      mcb.brand_cn_name as '品牌',
       sum(modp.original_price*modp.quantity) as '原价',
       sum(amount) as '实付',
       count(distinct mo.order_no) as '订单数',
       count(distinct mo.member_id) as '人数'
from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
left join mz_product mp on mp.spu_no =modp.spu_no
left join mz_common_brand mcb on mcb.id=mp.brand_id
where date(mo.paid_time) between '2022-{x}-{y}' and '2022-{x}-{y}'
and mcb.brand_cn_name in ('科颜氏')
group by mcb.brand_cn_name
    '''
    sql_h5=f'''
    select
        case when mop.sap_BrandCname='SKII' then 'SK-II' else mop.sap_BrandCname end  as '品牌',
       sum(mop.old_price*mop.quantity) as'原价',
       sum(mop.amount) as'实付',
       count(distinct mop.order_id)as '订单数',
       count(distinct mop.member_id) as'人数'
from mao_order mo inner join mao_order_product mop on mo.id =mop.order_id
where date(from_unixtime(mo.paid_time))between '2022-{x}-{y}' and '2022-{x}-{y}'
and mop.sap_BrandCname in ('科颜氏')
group by mop.sap_BrandCname
    '''

    data_brand_xiao=qf.data_fetcher_xiaochengxu(sql_xiao)
    # print(data_brand_xiao)
    data_brand_h5=qf.data_fetcher_h5(sql_h5)
    # print(data_brand_h5)
    if data_brand_h5.shape[0]!=0:
        data_zong=pd.concat((data_brand_xiao,data_brand_h5))
        # print(data_zong)
        data_zong_1=data_zong.groupby('品牌',as_index=False)['原价','实付','订单数','人数'].sum()
        # print(data_zong_1)
    else:
        data_zong_1=data_brand_xiao
    data_zong_1.to_csv('./data_old.csv')
    print(f'{x}-{y}  done')



if __name__ == '__main__':
    x=input('月份:')
    y=input('日期:')
    get_data(x,y)