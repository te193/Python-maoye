import pandas as pd
import numpy as np
import warnings
import openpyxl
import re
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')
qf=qfsql()

def get_data(month, day):
    sql_xiaochenxu=f'''
    select
       date_format(mo.paid_time,'%Y-%m-%d') as '天',
       case when modp.org_code='1019' then '1007/1019'
        WHEN modp.org_code='1007' then '1007/1019'
        else modp.org_code end  as '门店号',
        case WHEN modp.warehouse_name ='1007华强店自营' then'1007/1019华强店'
        WHEN modp.warehouse_name ='1019联营华强店' then'1007/1019华强店'
        ELSE modp.warehouse_name END as'门店',
       mcb.brand_cn_name as '品牌',
       sum(modp.original_price*modp.quantity) as '原价',
       sum(modp.amount) as '实付',
       sum(modp.quantity) as '件数',
       count(distinct mo.order_no) as '订单数',
       count(distinct (case when modp.delivery_type=2 then mo.id end))as'快递订单数',
       count(distinct (case when modp.delivery_type=1 then mo.id end)) as '自提订单数'
    from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
    left join mz_product mp on mp.spu_no=modp.spu_no
    left join mz_common_brand mcb on mcb.id=mp.brand_id
    where date(mo.paid_time) between '2022-{month}-1' and '2022-{month}-{day}'
    and mcb.brand_cn_name in ("兰蔻","娇韵诗","修丽可","赫莲娜","希思黎","科颜氏","迪奥","纪梵希","馥蕾诗","欧舒丹","欧莱雅",
    "苏秘","玫珂菲","古驰","博柏利","祖玛珑","碧欧泉","茱莉蔻","玉兰油","兰芝","理肤泉","贝玲妃","施丹兰","雅漾","欧珀莱","佰草集"
    ,"麦吉丽","欧蕙","毛戈平","薇姿","海蓝之谜","雅诗兰黛","资生堂","肌肤之钥","SK-II","圣罗兰","娇兰","娜斯","茵肤莎","伊丽莎白雅顿"
    ,"雪花秀","倩碧","芭比波朗","魅可","悦木之源","后","怡丽丝尔","黛珂","汤姆福特","朵梵","乔治阿玛尼","植村秀","雪肌精","欧珑","宝丽"
    ,"芳珂","AHAVA","菲洛嘉","奥伦纳素","玑妍之光",'博柏利')
    and modp.id not in (
    select distinct d.id
    from mz_order_product_refund r
    inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
    inner join mz_order o on d.order_no=o.order_no
    where o.paid_time between '2022-{month}-1 00:00:00' and '2022-{month}-{day} 23:59:59'
    and r.updated_at between '2022-{month}-1 00:00:00' and '2022-{month}-{day} 23:59:59'
    and r.audit_status=80
    )
    group by 天,门店号,品牌
    '''

    sql_h5=f'''
    select
       a.天,
       a.门店号,
       a.门店,
       a.品牌,
       sum(a.原价) as '原价',
       sum(a.实付) as '实付',
       sum(a.件数) as '件数',
       sum(a.订单数) as '订单数',
       count(distinct (case when a.delivery_type<>4 then a.out_trade_no end))as '快递订单数',
       count(distinct (case when a.delivery_type=4 then a.out_trade_no end))as '自提订单数'
    from (select
       date_format(from_unixtime(mo.paid_time),'%Y-%m-%d') as '天',
       case when mo.sap_shop_id='1019' then '1007/1019'
        WHEN mo.sap_shop_id='1007' then '1007/1019'
        else mo.sap_shop_id end  as '门店号',
        case WHEN ms.name ='华强北店-人气精选' then'1007/1019华强店'
        ELSE  ms.name END as'门店',
        case when mop.brand_name='SKII' then 'SK-II'
        when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
        when mop.brand_name='茵肤莎' then '茵芙莎'
        when mop.brand_name='皇后的秘诀' then '后'
        when mop.brand_name='the history of whoo' then '后'
        when mop.brand_name='Make up forever' then '玫珂菲'
        ELSE mop.brand_name  end as '品牌',
       mop.old_price*mop.quantity as '原价',
       mop.amount as '实付',
       mop.quantity as '件数',
       mo.order_no as '订单数',
       mo.out_trade_no,
       mo.delivery_type
        from mao_order mo left join mao_order_product mop on mop.order_id=mo.id
        left join mao_shop ms on mo.shop_id = ms.id
        where from_unixtime(mo.paid_time) between '2022-{month}-1 00:00:00' and '2022-{month}-{day} 23:59:59'
        and mop.id not in (
        select distinct p.id
        from mao_order o
        inner join mao_order_product p on p.order_id=o.id 
        inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
        where l.audit_at between '2022-{month}-1 00:00:00' and '2022-{month}-{day} 23:59:59'
        and from_unixtime(o.paid_time) between '2022-{month}-1 00:00:00' and '2022-{month}-{day} 23:59:59'
        and l.status in ('2','5'))
        ) a
        where a.品牌 in ("兰蔻","娇韵诗","修丽可","赫莲娜","希思黎","科颜氏","迪奥","纪梵希","馥蕾诗","欧舒丹","欧莱雅",
    "苏秘","玫珂菲","古驰","博柏利","祖玛珑","碧欧泉","茱莉蔻","玉兰油","兰芝","理肤泉","贝玲妃","施丹兰","雅漾","欧珀莱","佰草集"
    ,"麦吉丽","欧蕙","毛戈平","薇姿","海蓝之谜","雅诗兰黛","资生堂","肌肤之钥","SK-II","圣罗兰","娇兰","娜斯","茵肤莎","伊丽莎白雅顿"
    ,"雪花秀","倩碧","芭比波朗","魅可","悦木之源","后","怡丽丝尔","黛珂","汤姆福特","朵梵","乔治阿玛尼","植村秀","雪肌精","欧珑","宝丽"
    ,"芳珂","AHAVA","菲洛嘉","奥伦纳素","玑妍之光",'博柏利')
        group by a.天,a.门店号,a.品牌
    '''

    data_xiaochenxgu=qf.data_fetcher_xiaochengxu(sql_xiaochenxu)
    data_h5=qf.data_fetcher_h5(sql_h5)
    data_zong = pd.concat((data_xiaochenxgu, data_h5))
    warehouseName = pd.read_csv('../data/md.csv', encoding='gbk', engine='python')
    rest_2 = pd.merge(data_zong, warehouseName, left_on='门店号', right_on='门店号', how='left')
    print(data_zong.head())
    data_zong_1=rest_2[['天','门店号','门店名称','品牌','原价','实付','件数','订单数','快递订单数','自提订单数']]
    with pd.ExcelWriter(f'../data/{month}月各品牌分门店销售业绩.xlsx', mode='a', if_sheet_exists='replace',engine="openpyxl") as writer:
        data_zong_1.to_excel(writer,sheet_name='总的销售数据',index=False)
    # data_zong_1.to_excel(f'../data/{month}月各品牌分门店销售业绩.xlsx',index=False,sheet_name='总的销售数据')
    # data_zong_1 = data_zong.groupby(['天','门店号'], as_index=False)['原价', '实付', '订单数', '人数'].sum()
    # print(data_zong_1)


if __name__ == '__main__':
    # x=input('月份：')
    # y=input('日期：')
    get_data('9','17')