import pandas as pd
import numpy as np
import warnings
import re
from Sql.qfsql import qfsql
qf=qfsql()
warnings.filterwarnings('ignore')

# 1，护肤，彩妆，香水品类各品牌销售数据
def tab_1(star_time,end_time):
    category_sales_sql_xiao=f'''
    select
       ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'一级分类',
       mcb.brand_cn_name as '品牌',
       sum(modp.original_price*modp.quantity) as'原价',
       sum(modp.amount) as'实付',
       sum(modp.quantity) as'件数',
       count(distinct modp.order_no) as '订单数'
from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no
left join mz_product mp on modp.spu_no=mp.spu_no
left join mz_common_brand mcb on mcb.id=mp.brand_id
left join mz_product_category mpc1 on mp.cat_id=mpc1.id
left join mz_product_category mpc2 on mpc2.id=mpc1.pid
left join mz_product_category mpc3 on mpc3.id=mpc2.pid
where mo.paid_time between '{star_time} 00:00:00' and '{end_time} 23:59:59'
and modp.id not in (select distinct d.id
from mz_order_product_refund r
inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
inner join mz_order o on d.order_no=o.order_no
where o.paid_time between '{star_time} 00:00:00' and '{end_time} 23:59:59'
and r.updated_at between '{star_time} 00:00:00' and '{end_time} 23:59:59'
and r.audit_status=80)
and  ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) ) in ('护肤','彩妆','香水')
group by 一级分类,品牌
    '''
    category_sales_sql_h5=f'''
    with tmp as (
select
       mpc1.title  as'三级分类',
	   ifnull (mpc2.title,mpc1.title ) as'二级分类' ,
       case when mop.brand_name='SKII' then 'SK-II'
       when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
       when mop.brand_name='茵肤莎' then '茵芙莎'
       when mop.brand_name='皇后的秘诀' then '后'
       when mop.brand_name='the history of whoo' then '后'
       when mop.brand_name='Make up forever' then '玫珂菲'
       when mop.brand_name='Coach' then '蔻驰'
       when mop.brand_name='BURBERRY' then '博柏利'
       ELSE mop.brand_name  end as '品牌',
       mop.old_price*mop.quantity as '原价',
       mop.amount as '实付',
       mop.quantity as'件数',
       mop.order_id as '订单数'
from mao_order o
inner join mao_order_product mop on mop.order_id=o.id
left join mao_product_category mpc1 on mpc1.id=mop.cat_id
left join mao_product_category mpc2 on mpc2.id=mpc1.pid
left join mao_product_category mpc3 on mpc3.id=mpc2.pid
where from_unixtime(o.paid_time)between '{star_time} 00:00:00' and '{end_time} 23:59:59'
and mop.id not in (
select distinct p.id
from mao_order o
inner join mao_order_product p on p.order_id=o.id
inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
where l.audit_at between '{star_time} 00:00:00' and '{end_time} 23:59:59'
and from_unixtime(o.paid_time)between '{star_time} 00:00:00' and '{end_time} 23:59:59'
and l.status in ('2','5'))
)
select
       二级分类 as '一级分类',
       品牌,
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct tmp.订单数) as '订单数'
from tmp
where tmp.二级分类 in ('护肤','彩妆')
group by 二级分类,品牌
union all
select
       三级分类 as '一级分类',
       品牌,
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct tmp.订单数) as '订单数'
from tmp
where tmp.三级分类 in ('香水')
group by 三级分类,品牌
    '''

    data_category_salaes_sql_xiao=qf.data_fetcher_xiaochengxu(category_sales_sql_xiao)
    data_category_salaes_sql_h5=qf.data_fetcher_h5(category_sales_sql_h5)
    df1=data_category_salaes_sql_xiao.append(data_category_salaes_sql_h5)
    # df1=df1.groupby(['一级分类','品牌'],as_index=False)[['原价','实付','件数','订单数']].sum()
    df1=df1.groupby(['一级分类','品牌'],as_index=False).agg({'原价':'sum','实付':'sum','件数':'sum','订单数':'sum'})
    return df1

# 2,集团品牌各门店，各月,汇总数据销售数据
def tab_2(start_time,end_time):
    brand_sql_xiao=f"""
    select
       mcb.brand_cn_name as '品牌',
       case when modp.org_code='1019' then '1007/1019'
       WHEN modp.org_code='1007' then '1007/1019'
       else modp.org_code end  as '门店号',
       case WHEN modp.warehouse_name ='1007华强店自营' then'1007/1019华强店'
       WHEN modp.warehouse_name ='1019联营华强店' then'1007/1019华强店'
       WHEN modp.warehouse_name ='茂业天地华强北店-人气精选' then'1007/1019华强店'
       WHEN modp.warehouse_name ='茂业天地华强北店-国际美妆' then'1007/1019华强店'
       ELSE modp.warehouse_name END as'门店',
       date_format(mo.paid_time,'%Y-%m') as '月',
       sum(modp.original_price*modp.quantity) as '原价',
       sum(modp.amount) as '实付',
       sum(modp.quantity) as '件数',
       count(distinct modp.member_id) as '购买人数',
       count(distinct mo.order_no) as '订单数',
       count(distinct (case when modp.delivery_type=2 then mo.id end))as'快递订单数',
       count(distinct (case when modp.delivery_type=1 then mo.id end)) as '自提订单数'
from mz_order mo left join mz_order_delivery_product modp on mo.order_no = modp.order_no
left join mz_product mp on mp.spu_no=modp.spu_no
left join mz_common_brand mcb on mcb.id=mp.brand_id
where mo.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and modp.id not in (select distinct d.id
from mz_order_product_refund r
inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
inner join mz_order o on d.order_no=o.order_no
where o.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.updated_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.audit_status=80)
and mcb.brand_cn_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰","雪肌精/高丝","祖玛珑","茵芙莎","蔻驰")
group by 品牌,门店号,月
    """
    brand_sql_h5=f"""
select
       case when mop.brand_name='SKII' then 'SK-II'
       when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
       when mop.brand_name='茵肤莎' then '茵芙莎'
       when mop.brand_name='皇后的秘诀' then '后'
       when mop.brand_name='the history of whoo' then '后'
       when mop.brand_name='Make up forever' then '玫珂菲'
       when mop.brand_name='Coach' then '蔻驰'
       when mop.brand_name='BURBERRY' then '博柏利'
       ELSE mop.brand_name  end as '品牌',
       case when mo.sap_shop_id='1019' then '1007/1019'
       WHEN mo.sap_shop_id='1007' then '1007/1019'
       else mo.sap_shop_id end  as '门店号',
       case WHEN ms.name ='华强北店-人气精选' then'1007/1019华强店'
       ELSE  ms.name END as'门店',
       date_format(from_unixtime(mo.paid_time),'%Y-%m') as '月',
       sum(mop.old_price*mop.quantity) as '原价',
       sum(mop.amount) as '实付',
       sum(mop.quantity) as '件数',
       count(distinct mo.member_id) as '购买人数',
       count(distinct mo.out_trade_no) as '订单数',
       count(distinct (case when mo.delivery_type<>4 then mo.out_trade_no end))as '快递订单数',
       count(distinct (case when mo.delivery_type=4 then mo.out_trade_no end))as '自提订单数'
from mao_order mo left join mao_order_product mop on mo.id=mop.order_id
left join mao_shop ms on ms.id=mop.shop_id
where from_unixtime(mo.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and mop.id not in (
select distinct p.id
from mao_order o
inner join mao_order_product p on p.order_id=o.id
inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
where l.audit_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and from_unixtime(o.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and l.status in ('2','5'))
and mo.sap_shop_id !='5060'
and mop.brand_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰","雪肌精/高丝","祖玛珑",
                          "茵芙莎","Make up forever","蔻驰")
group by 品牌,门店号,月
"""
    df1=qf.data_fetcher_xiaochengxu(brand_sql_xiao)
    df2=qf.data_fetcher_h5(brand_sql_h5)
    df_brand_sale_detail=df1.append(df2)

    # 集团品牌销售详情
    brand_sale=df_brand_sale_detail.groupby(['品牌'],as_index=False)[['原价','实付','件数','购买人数','订单数','快递订单数','自提订单数']].sum()
    # 集团品牌各月销售数据
    brand_month_sale=df_brand_sale_detail.groupby(['品牌','月'],as_index=False)[['原价','实付','件数','购买人数','订单数','快递订单数','自提订单数']].sum()
    # 集团品牌各门店销售数据
    brand_org_dale=df_brand_sale_detail.groupby(['品牌','门店号'],as_index=False)[['原价','实付','件数','购买人数','订单数','快递订单数','自提订单数']].sum()
    df_org_shop=pd.read_csv('./md.csv',encoding='gbk',engine='python')
    brand_org_dale=pd.merge(brand_org_dale,df_org_shop,on=['门店号'],how='inner')
    brand_org_dale=brand_org_dale[['品牌','门店号','warehouse_name','原价','实付','件数','购买人数','订单数','快递订单数','自提订单数']]
    return brand_sale,brand_month_sale,brand_org_dale


# 3，品牌新老用户数据
def tab_3(start_time,end_time):
    brand_sale_new_old_members_xiao=f'''
    with tmp as (
select
       mcb.brand_cn_name as '品牌',
       mo.member_id,
       modp.original_price*modp.quantity as '原价',
       modp.amount as '实付',
       modp.quantity as '件数',
       modp.order_no
from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no
left join mz_product mp on modp.spu_no=mp.spu_no
left join mz_common_brand mcb on mcb.id=mp.brand_id
where mo.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and modp.id not in (select distinct d.id
from mz_order_product_refund r
inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
inner join mz_order o on d.order_no=o.order_no
where o.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.updated_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.audit_status=80)
and mcb.brand_cn_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰","雪肌精/高丝","祖玛珑","茵芙莎","蔻驰")
)
select
       '新用户' as '用户类别',
       品牌,
       count(distinct member_id) as'购买人数',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '销售件数',
       count(distinct order_no) as '订单数'
from tmp where tmp.member_id in (select id from mz_member mm where date(created_at) between '{start_time}' and '{end_time}')
group by 品牌
union all
select
       '老用户' as '用户类别',
       品牌,
       count(distinct member_id) as'购买人数',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '销售件数',
       count(distinct order_no) as '订单数'
from tmp where tmp.member_id not in (select id from mz_member mm where date(created_at) between '{start_time}' and '{end_time}')
group by 品牌

    
    '''
    brand_sale_new_old_members_h5=f'''
with tmp as (
select
       mpc1.title  as'三级分类',
	   ifnull (mpc2.title,mpc1.title ) as'二级分类' ,
       case when p.brand_name='SKII' then 'SK-II'
       when p.brand_name='汤姆&middot;福特' then '汤姆福特'
       when p.brand_name='茵肤莎' then '茵芙莎'
       when p.brand_name='皇后的秘诀' then '后'
       when p.brand_name='the history of whoo' then '后'
       when p.brand_name='Make up forever' then '玫珂菲'
       when p.brand_name='Coach' then '蔻驰'
       when p.brand_name='BURBERRY' then '博柏利'
       ELSE p.brand_name  end as '品牌',
       p.old_price*p.quantity as '原价',
       p.amount as '实付',
       p.quantity as'件数',
       p.order_id,
       o.member_id
from mao_order o
inner join mao_order_product p on p.order_id=o.id
left join mao_product_category mpc1 on mpc1.id=p.cat_id
left join mao_product_category mpc2 on mpc2.id=mpc1.pid
left join mao_product_category mpc3 on mpc3.id=mpc2.pid
where from_unixtime(o.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and p.id not in (
select distinct p.id
from mao_order o
inner join mao_order_product p on p.order_id=o.id
inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
where l.audit_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and from_unixtime(o.paid_time)between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and l.status in ('2','5'))
and p.brand_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰","雪肌精/高丝","祖玛珑",
                          "茵芙莎","Make up forever","蔻驰")
)
select
       '新用户' as '用户类别',
       品牌,
       count(distinct member_id) as'购买人数',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '销售件数',
       count(distinct order_id) as '订单数'
from tmp where tmp.member_id in (select id from mao_member mm where date(created_at)  between '{start_time}' and '{end_time}')
group by 品牌
union all
select
       '老用户' as '用户类别',
       品牌,
       count(distinct member_id) as'购买人数',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '销售件数',
       count(distinct order_id) as '订单数'
from tmp where tmp.member_id not in (select id from mao_member mm where date(created_at) between '{start_time}' and '{end_time}')
group by 品牌
'''
    df_new_old_member_brand_sale_xiao=qf.data_fetcher_xiaochengxu(brand_sale_new_old_members_xiao)
    df_new_old_member_brand_sale_h5=qf.data_fetcher_h5(brand_sale_new_old_members_h5)
    df1=df_new_old_member_brand_sale_xiao.append(df_new_old_member_brand_sale_h5)
    ## 各品牌新老用户销售数据
    df2=df1.groupby(['用户类别','品牌'],as_index=False)[['购买人数','原价','实付','销售件数','订单数']].sum()
    return df2


# 4,各月和各平台销售数据
def tab_4(start_time,end_time):
    month_sql_xiaochengxu=f'''
    with tmp as(
select
       date_format(mo.paid_time,'%Y-%m') as '月',
       modp.original_price*modp.quantity as '原价',
       modp.amount as '实付',
       modp.quantity as '件数',
       modp.member_id,
       mo.order_no ,
       modp.delivery_type,
       mo.id,
       mo.client
from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no
where mo.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and modp.id not in (select distinct d.id
from mz_order_product_refund r
inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
inner join mz_order o on d.order_no=o.order_no
where o.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.updated_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.audit_status=80)
)
select
       '小程序' as '平台',
       月,
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct member_id) as '人数',
       count(distinct order_no) as '订单数',
       count(distinct (case when tmp.delivery_type=2 then tmp.id end))as'快递订单数',
       count(distinct (case when tmp.delivery_type=1 then tmp.id end)) as '自提订单数'
from tmp where client!='huiju'
group by 月
union all
select
       '荟聚平台' as '平台',
       月,
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct member_id) as '人数',
       count(distinct order_no) as '订单数',
       count(distinct (case when tmp.delivery_type=2 then tmp.id end))as'快递订单数',
       count(distinct (case when tmp.delivery_type=1 then tmp.id end)) as '自提订单数'
from tmp where client='huiju'
group by 月

    '''
    month_sql_h5=f'''
select
       'h5平台' as '平台',
       date_format(from_unixtime(mo.paid_time),'%Y-%m') as '月',
       sum(mop.old_price*mop.quantity) as '原价',
       sum(mop.amount) as '实付',
       sum(mop.quantity) as '件数',
       count(distinct mo.member_id) as '人数',
       count(distinct mo.out_trade_no) as '订单数',
       count(distinct (case when mo.delivery_type<>4 then mo.out_trade_no end))as '快递订单数',
       count(distinct (case when mo.delivery_type=4 then mo.out_trade_no end))as '自提订单数'
from mao_order mo left join mao_order_product mop on mo.id=mop.order_id
where from_unixtime(mo.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and mop.id not in (
select distinct p.id
from mao_order o
inner join mao_order_product p on p.order_id=o.id
inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
where l.audit_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and from_unixtime(o.paid_time)between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and l.status in ('2','5'))
and mo.sap_shop_id!='5060'
group by 月
'''
    platform_sql_xiaochengxu= f'''
        with tmp as(
    select
           date_format(mo.paid_time,'%Y-%m') as '月',
           modp.original_price*modp.quantity as '原价',
           modp.amount as '实付',
           modp.quantity as '件数',
           modp.member_id,
           mo.order_no ,
           modp.delivery_type,
           mo.id,
           mo.client
    from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no
    where mo.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and modp.id not in (select distinct d.id
    from mz_order_product_refund r
    inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
    inner join mz_order o on d.order_no=o.order_no
    where o.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and r.updated_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and r.audit_status=80)
    )
    select
           '小程序' as '平台',
           # 月,
           sum(原价) as '原价',
           sum(实付) as '实付',
           sum(件数) as '件数',
           count(distinct member_id) as '人数',
           count(distinct order_no) as '订单数',
           count(distinct (case when tmp.delivery_type=2 then tmp.id end))as'快递订单数',
           count(distinct (case when tmp.delivery_type=1 then tmp.id end)) as '自提订单数'
    from tmp where client!='huiju'
    # group by 月
    union all
    select
           '荟聚平台' as '平台',
           # 月,
           sum(原价) as '原价',
           sum(实付) as '实付',
           sum(件数) as '件数',
           count(distinct member_id) as '人数',
           count(distinct order_no) as '订单数',
           count(distinct (case when tmp.delivery_type=2 then tmp.id end))as'快递订单数',
           count(distinct (case when tmp.delivery_type=1 then tmp.id end)) as '自提订单数'
    from tmp where client='huiju'
    # group by 月

        '''
    platform_sql_h5 = f'''
    select
           'h5平台' as '平台',
           # date_format(from_unixtime(mo.paid_time),'%Y-%m') as '月',
           sum(mop.old_price*mop.quantity) as '原价',
           sum(mop.amount) as '实付',
           sum(mop.quantity) as '件数',
           count(distinct mo.member_id) as '人数',
           count(distinct mo.out_trade_no) as '订单数',
           count(distinct (case when mo.delivery_type<>4 then mo.out_trade_no end))as '快递订单数',
           count(distinct (case when mo.delivery_type=4 then mo.out_trade_no end))as '自提订单数'
    from mao_order mo left join mao_order_product mop on mo.id=mop.order_id
    where from_unixtime(mo.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and mop.id not in (
    select distinct p.id
    from mao_order o
    inner join mao_order_product p on p.order_id=o.id
    inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
    where l.audit_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and from_unixtime(o.paid_time)between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and l.status in ('2','5'))
    and mo.sap_shop_id!='5060'
    # group by 月
    '''
    df1=qf.data_fetcher_xiaochengxu(month_sql_xiaochengxu)
    df2=qf.data_fetcher_h5(month_sql_h5)
    platform_month_sale_data=df1.append(df2)
    df3=qf.data_fetcher_xiaochengxu(platform_sql_xiaochengxu)
    df4=qf.data_fetcher_h5(platform_sql_h5)
    platform_sale_data=df3.append(df4)

    # 各平台销售数据
    # platform_sale_data=platform_month_sale_data.groupby(['平台'],as_index=False)[['原价','实付','件数','人数','订单数','快递订单数','自提订单数']].sum()

    #各月销售数据
    month_sale_data=platform_month_sale_data.groupby(['月'],as_index=False)[['原价','实付','件数','人数','订单数','快递订单数','自提订单数']].sum()
    return platform_sale_data,month_sale_data


# 5,各门店销售数据
def tab_5(start_time,end_time):
    sql_org_sale_xiao=f'''
    select
       date_format(mo.paid_time,'%Y-%m') as '月',
       case when modp.org_code='1019' then '1007/1019'
       WHEN modp.org_code='1007' then '1007/1019'
       else modp.org_code end  as '门店号',
       case WHEN modp.warehouse_name ='1007华强店自营' then'1007/1019华强店'
       WHEN modp.warehouse_name ='1019联营华强店' then'1007/1019华强店'
       WHEN modp.warehouse_name ='茂业天地华强北店-人气精选' then'1007/1019华强店'
       WHEN modp.warehouse_name ='茂业天地华强北店-国际美妆' then'1007/1019华强店'
       ELSE modp.warehouse_name END as'门店',
       sum(modp.original_price*modp.quantity) as '原价',
       sum(modp.amount) as '实付',
       sum(modp.quantity) as '件数',
       count(distinct modp.member_id) as '购买人数',
       count(distinct mo.order_no) as '订单数',
       count(distinct (case when modp.delivery_type=2 then mo.id end))as'快递订单数',
       count(distinct (case when modp.delivery_type=1 then mo.id end)) as '自提订单数'
from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no
where mo.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and modp.id not in (select distinct d.id
from mz_order_product_refund r
inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
inner join mz_order o on d.order_no=o.order_no
where o.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.updated_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.audit_status=80)
group by 月,门店号
    '''
    sql_org_sale_h5=f'''
select
       date_format(from_unixtime(mo.paid_time),'%Y-%m') as '月',
       case when mo.sap_shop_id='1019' then '1007/1019'
       WHEN mo.sap_shop_id='1007' then '1007/1019'
       else mo.sap_shop_id end  as '门店号',
       case WHEN ms.name ='华强北店-人气精选' then'1007/1019华强店'
       ELSE  ms.name END as'门店',
       sum(mop.old_price*mop.quantity) as '原价',
       sum(mop.amount) as '实付',
       sum(mop.quantity) as '件数',
       count(distinct mo.member_id) as '购买人数',
       count(distinct mo.out_trade_no) as '订单数',
       count(distinct (case when mo.delivery_type<>4 then mo.out_trade_no end))as '快递订单数',
       count(distinct (case when mo.delivery_type=4 then mo.out_trade_no end))as '自提订单数'
from mao_order mo left join mao_order_product mop on mo.id=mop.order_id
left join mao_shop ms on ms.id=mop.shop_id
where from_unixtime(mo.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and mop.id not in (
select distinct p.id
from mao_order o
inner join mao_order_product p on p.order_id=o.id
inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
where l.audit_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and from_unixtime(o.paid_time)between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and l.status in ('2','5'))
and mop.old_price<999999
group by 月,门店号
'''
    df1=qf.data_fetcher_xiaochengxu(sql_org_sale_xiao)
    df2=qf.data_fetcher_h5(sql_org_sale_h5)
    data_org_month_sqle=df1.append(df2)
    df_org_shop = pd.read_csv('./md.csv', encoding='gbk', engine='python')
    # 各门店销售数据
    data_org_sale_detail=data_org_month_sqle.groupby(['门店号'],as_index=False)[['原价','实付','件数','购买人数','订单数','快递订单数','自提订单数']].sum()
    data_org_sale_detail = pd.merge(data_org_sale_detail, df_org_shop, on=['门店号'], how='left')
    data_org_sale_detail=data_org_sale_detail[['门店号','warehouse_name','原价','实付','件数','购买人数','订单数','快递订单数','自提订单数']]
    # 各门店各月销售数据
    data_org_month_sale_detail=data_org_month_sqle.groupby(['门店号','月'],as_index=False)[['原价','实付','件数','购买人数','订单数','快递订单数','自提订单数']].sum()
    data_org_month_sale_detail = pd.merge(data_org_month_sale_detail, df_org_shop, on=['门店号'], how='inner')
    data_org_month_sale_detail = data_org_month_sale_detail[['门店号', 'warehouse_name','月','原价', '实付', '件数', '购买人数', '订单数', '快递订单数', '自提订单数']]
    return  data_org_sale_detail,data_org_month_sale_detail


# 6，各平台新老用户销售数据
def tab_6(start_time,end_time):
    platform_new_old_member_sql_xiao=f'''
    with tmp as(
select
       date_format(mo.paid_time,'%Y-%m') as '月',
       modp.original_price*modp.quantity as '原价',
       modp.amount as '实付',
       modp.quantity as '件数',
       modp.member_id,
       mo.order_no ,
       modp.delivery_type,
       mo.id,
       mo.client
from mz_order mo left join mz_order_delivery_product modp on mo.order_no=modp.order_no
where mo.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and modp.id not in (select distinct d.id
from mz_order_product_refund r
inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
inner join mz_order o on d.order_no=o.order_no
where o.paid_time between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.updated_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and r.audit_status=80)
)
select
       '小程序新用户' as '用户类别',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct member_id) as '人数',
       count(distinct order_no) as '订单数',
       count(distinct (case when tmp.delivery_type=2 then tmp.id end))as'快递订单数',
       count(distinct (case when tmp.delivery_type=1 then tmp.id end)) as '自提订单数'
from tmp where client!='huiju'
and member_id in (select id from mz_member where date(created_at) between '{start_time}' and '{end_time}')
union all
    select
       '小程序老用户' as '用户类别',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct member_id) as '人数',
       count(distinct order_no) as '订单数',
       count(distinct (case when tmp.delivery_type=2 then tmp.id end))as'快递订单数',
       count(distinct (case when tmp.delivery_type=1 then tmp.id end)) as '自提订单数'
from tmp where client!='huiju'
and member_id not in (select id from mz_member where date(created_at) between '{start_time}' and '{end_time}')
union all
select
       '荟聚新用户' as '用户类别',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct member_id) as '人数',
       count(distinct order_no) as '订单数',
       count(distinct (case when tmp.delivery_type=2 then tmp.id end))as'快递订单数',
       count(distinct (case when tmp.delivery_type=1 then tmp.id end)) as '自提订单数'
from tmp where client='huiju'
and member_id in (select id from mz_member where date(created_at) between  '{start_time}' and '{end_time}')
union all
select
       '荟聚老用户' as '用户类别',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct member_id) as '人数',
       count(distinct order_no) as '订单数',
       count(distinct (case when tmp.delivery_type=2 then tmp.id end))as'快递订单数',
       count(distinct (case when tmp.delivery_type=1 then tmp.id end)) as '自提订单数'
from tmp where client='huiju'
and member_id not in (select id from mz_member where date(created_at) between '{start_time}' and '{end_time}')
    '''
    platform_new_old_member_sql_h5=f'''
with tmp as (
    select
    mop.old_price*mop.quantity as '原价',
    mop.amount as '实付',
    mop.quantity as '件数',
    mop.order_id,
    mo.member_id,
    mo.delivery_type,
    mo.out_trade_no
    from mao_order mo
    inner join mao_order_product mop on mop.order_id=mo.id
    where from_unixtime(mo.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and mop.id not in (
    select distinct p.id
    from mao_order o
    inner join mao_order_product p on p.order_id=o.id
    inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
    where l.audit_at between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and from_unixtime(o.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
    and l.status in ('2', '5'))
    )
select
        'h5新用户' as '用户类别',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct member_id) as '人数',
       count(distinct out_trade_no) as '订单数',
       count(distinct (case when tmp.delivery_type<>4 then tmp.out_trade_no end))as '快递订单数',
	   count(distinct (case when tmp.delivery_type=4 then tmp.out_trade_no end))as '自提订单数'
from tmp where member_id in (select id from mao_member where date(created_at) between '{start_time}' and '{end_time}')
union all
select
        'h5老用户' as '用户类别',
       sum(原价) as '原价',
       sum(实付) as '实付',
       sum(件数) as '件数',
       count(distinct member_id) as '人数',
       count(distinct out_trade_no) as '订单数',
       count(distinct (case when tmp.delivery_type<>4 then tmp.out_trade_no end))as '快递订单数',
	   count(distinct (case when tmp.delivery_type=4 then tmp.out_trade_no end))as '自提订单数'
from tmp where member_id not in (select id from mao_member where date(created_at) between '{start_time}' and '{end_time}')
'''
    df1=qf.data_fetcher_xiaochengxu(platform_new_old_member_sql_xiao)
    df2=qf.data_fetcher_h5(platform_new_old_member_sql_h5)
    platform_new_old_member_data=df1.append(df2)
    return platform_new_old_member_data

# 7,各品牌复购人数查询
def tab_7(start_time,end_time):
    number_brand_repurchases_sql_xiao=f'''
with a as(
select
       mo.order_no,
       mo.member_id,
       modp.spu_no,
       mcb.brand_cn_name
from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
left join mz_product mp on modp.spu_no=mp.spu_no
left join mz_common_brand mcb on mp.brand_id=mcb.id
where date(mo.paid_time) between '{start_time}' and '{end_time}'
and brand_cn_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰","雪肌精/高丝","祖玛珑","茵芙莎","蔻驰")
)
select
       c.brand_cn_name as '品牌',
       c.复购人数,
       d.购买人数,
       c.复购人数/d.购买人数 as '复购率'
from (select
             b.brand_cn_name,
             count(distinct member_id) as '复购人数'
        from (select
             a.brand_cn_name,
             a.member_id
    from a group by a.brand_cn_name,a.member_id having count(distinct order_no)>1) b
    group by b.brand_cn_name) c
    left join (select a.brand_cn_name,count(distinct member_id) as '购买人数' from a group by a.brand_cn_name) d
on c.brand_cn_name=d.brand_cn_name
'''
    number_brand_repurchases_sql_h5=f'''
with a as(
select
       mo.order_no,
       mo.member_id,
       case when mop.brand_name='SKII' then 'SK-II'
       when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
       when mop.brand_name='茵肤莎' then '茵芙莎'
       when mop.brand_name='皇后的秘诀' then '后'
       when mop.brand_name='the history of whoo' then '后'
       when mop.brand_name='Make up forever' then '玫珂菲'
       when mop.brand_name='Coach' then '蔻驰'
       when mop.brand_name='BURBERRY' then '博柏利'
       ELSE mop.brand_name  end as 'brand_cn_name'
from mao_order mo
inner join mao_order_product mop on mop.order_id=mo.id
where date(from_unixtime(mo.paid_time)) between '{start_time}' and '{end_time}'
and mop.brand_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰","雪肌精/高丝","祖玛珑",
                          "茵芙莎","Make up forever","蔻驰")
)
select
       c.brand_cn_name as '品牌',
       c.复购人数,
       d.购买人数,
       c.复购人数/d.购买人数 as '复购率'
from (select
             b.brand_cn_name,
             count(distinct member_id) as '复购人数'
        from (select
             a.brand_cn_name,
             a.member_id
    from a group by a.brand_cn_name,a.member_id having count(distinct order_no)>1) b
    group by b.brand_cn_name) c
    left join (select a.brand_cn_name,count(distinct member_id) as '购买人数' from a group by a.brand_cn_name) d
on c.brand_cn_name=d.brand_cn_name
'''
    df1=qf.data_fetcher_xiaochengxu(number_brand_repurchases_sql_xiao)
    df2=qf.data_fetcher_h5(number_brand_repurchases_sql_h5)
    number_brand_repurchases_data=df1.append(df2)
    number_brand_repurchases_data=number_brand_repurchases_data.groupby(['品牌'],as_index=False)[['复购人数','购买人数']].sum()
    number_brand_repurchases_data['复购率']=number_brand_repurchases_data['复购人数']/number_brand_repurchases_data['购买人数']
    return number_brand_repurchases_data


#8，各平台复购人数查询
def tab_8(start_time,end_time):
    number_platform_re_purchasers_sql_xiao=f'''
with a as (
select
       mo.order_no,
       mo.member_id,
       modp.spu_no,
       case when mo.client !='huiju' then '小程序平台'
       when mo.client ='huiju' then '荟聚平台'
       else mo.client end as '平台'
from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
left join mz_product mp on modp.spu_no=mp.spu_no
left join mz_common_brand mcb on mp.brand_id=mcb.id
where date(mo.paid_time) between '{start_time}' and '{end_time}')
select
       c.平台,
       c.复购人数,
       d.购买人数,
       c.复购人数/d.购买人数 as '复购率'
from (select
             b.平台,
             count(distinct member_id) as '复购人数'
        from (select
             a.平台,
             a.member_id
    from a group by a.平台,a.member_id having count(distinct order_no)>1) b
    group by b.平台) c
    left join (select a.平台,count(distinct member_id) as '购买人数' from a group by a.平台) d
on c.平台=d.平台
'''
    number_platform_re_purchasers_sql_h5=f'''
    with a as(
select
       mo.order_no,
       mo.member_id,
			 'h5平台' as '平台'
from mao_order mo
inner join mao_order_product mop on mop.order_id=mo.id
where date(from_unixtime(mo.paid_time)) between '{start_time}' and '{end_time}'
)
select
       c.平台,
       c.复购人数,
       d.购买人数,
       c.复购人数/d.购买人数 as '复购率'
from (select
             b.平台,
             count(distinct member_id) as '复购人数'
        from (select
             a.平台,
             a.member_id
    from a group by a.平台,a.member_id having count(distinct order_no)>1) b
    group by b.平台) c
    left join (select a.平台,count(distinct member_id) as '购买人数' from a group by a.平台) d
on c.平台=d.平台
    '''
    df1=qf.data_fetcher_xiaochengxu(number_platform_re_purchasers_sql_xiao)
    df2=qf.data_fetcher_h5(number_platform_re_purchasers_sql_h5)
    number_platform_re_purchasers_data=df1.append(df2)
    number_platform_re_purchasers_data['复购率']=number_platform_re_purchasers_data['复购人数']/number_platform_re_purchasers_data['购买人数']
    return number_platform_re_purchasers_data

# 各品牌唤醒人数查询
def tab_9(start_time,end_time):
    number_brand_awakeners_sql_xiao=f'''
select
       tmp.brand_cn_name as '品牌',
       count(distinct tmp.member_id) as '唤醒人数'
from (
select
       tmp1.member_id,
       tmp1.min_time,
       tmp2.max_time,
       datediff(tmp1.min_time,tmp2.max_time) as 'time_interval',
       tmp1.brand_cn_name
from (
# 22年最早支付时间
select
       mo.member_id,
       mcb.brand_cn_name,
       min(mo.paid_time) as 'min_time'
from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
left join mz_product mp on mp.spu_no=modp.spu_no
left join mz_common_brand mcb on mcb.id=mp.brand_id
where date(mo.paid_time) between '{start_time}' and '{end_time}'
and mcb.brand_cn_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰","雪肌精/高丝","祖玛珑","茵芙莎","蔻驰")
group by mo.member_id,mcb.brand_cn_name) tmp1 left join (
# 22年之前最晚支付时间
select
       mo.member_id,
       mcb.brand_cn_name,
       max(mo.paid_time) as 'max_time'
from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
left join mz_product mp on mp.spu_no=modp.spu_no
left join mz_common_brand mcb on mcb.id=mp.brand_id
where date(mo.paid_time) <'{start_time}'
and mcb.brand_cn_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰","雪肌精/高丝","祖玛珑","茵芙莎","蔻驰")
group by mo.member_id,mcb.brand_cn_name) tmp2
on tmp1.member_id = tmp2.member_id and tmp1.brand_cn_name=tmp2.brand_cn_name) tmp
where tmp.time_interval>=180
group by tmp.brand_cn_name
'''
    number_brand_awakeners_sql_h5=f'''
select
       tmp.品牌,
       count(distinct tmp.member_id) as '唤醒人数'
from (
select
       tmp1.member_id,
       tmp1.min_time,
       tmp2.max_time,
       datediff(tmp1.min_time,tmp2.max_time) as 'time_interval',
       tmp1.品牌
from (
select
       mo.member_id,
       case when mop.brand_name='SKII' then 'SK-II'
       when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
       when mop.brand_name='茵肤莎' then '茵芙莎'
       when mop.brand_name='皇后的秘诀' then '后'
       when mop.brand_name='the history of whoo' then '后'
       when mop.brand_name='Make up forever' then '玫珂菲'
       when mop.brand_name='Coach' then '蔻驰'
       when mop.brand_name='BURBERRY' then '博柏利'
       ELSE mop.brand_name  end as '品牌',
       min(from_unixtime(mo.paid_time)) as 'min_time'
from mao_order mo left join mao_order_product mop on mo.id=mop.order_id
left join mao_shop ms on ms.id=mop.shop_id
where from_unixtime(mo.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59'
and mop.brand_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰")
group by mo.member_id,品牌) tmp1
left join (
select
       mo.member_id,
       case when mop.brand_name='SKII' then 'SK-II'
       when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
       when mop.brand_name='茵肤莎' then '茵芙莎'
       when mop.brand_name='皇后的秘诀' then '后'
       when mop.brand_name='the history of whoo' then '后'
       when mop.brand_name='Make up forever' then '玫珂菲'
       when mop.brand_name='Coach' then '蔻驰'
       when mop.brand_name='BURBERRY' then '博柏利'
       ELSE mop.brand_name  end as '品牌',
       max(from_unixtime(mo.paid_time)) as 'max_time'
from mao_order mo left join mao_order_product mop on mo.id=mop.order_id
left join mao_shop ms on ms.id=mop.shop_id
where from_unixtime(mo.paid_time)<'{start_time} 00:00:00'
and mop.brand_name in ("BURBERRY","SKII","the history of whoo","乔治阿玛尼","伊丽莎白雅顿","佰草集","修丽可","倩碧","兰芝",
                          "兰蔻","古驰","圣罗兰","奥伦纳素","娇兰","娇韵诗","娜斯","宝丽","希思黎","怡丽丝尔","悦木之源","施丹兰",
                          "朵梵","植村秀","欧珀莱","欧珑","欧莱雅","欧蕙","毛戈平","汤姆福特","海蓝之谜","玉兰油","玫珂菲","珂芙缦",
                          "理肤泉","碧欧泉","祖马龙","科颜氏","纪梵希","肌肤之钥","芭比波朗","芳珂","苏秘","茱莉蔻","茵肤莎","菲洛嘉",
                          "薇姿","贝玲妃","资生堂","赫莲娜","迪奥","雅漾","雅诗兰黛","雪肌精","雪花秀","馥蕾诗","魅可","麦吉丽",
                          "黛珂","AHAVA","Coach","悦诗风吟","玑妍之光","SK-II","后","博柏利","古驰")
group by mo.member_id,品牌)tmp2
on tmp1.member_id=tmp2.member_id and tmp1.品牌=tmp2.品牌) tmp
where tmp.time_interval>=180
group by tmp.品牌
'''
    df1=qf.data_fetcher_xiaochengxu(number_brand_awakeners_sql_xiao)
    df2=qf.data_fetcher_h5(number_brand_awakeners_sql_h5)
    number_brand_awakeners_data=df1.append(df2)
    number_brand_awakeners_data=number_brand_awakeners_data.groupby(['品牌'],as_index=False)['唤醒人数'].sum()
    return number_brand_awakeners_data


# 各平台唤醒人数
def tab_10(start_time,end_time):
    number_people_awakened_on_platform_sql_xiao=f'''
select
       tmp.平台,
       count(distinct member_id) as '唤醒人数'
from (
select
       tmp1.member_id,
       tmp1.min_time,
       tmp2.max_time,
       datediff(tmp1.min_time,tmp2.max_time) as 'time_interval',
       tmp1.平台
from (
select
       mo.member_id,
       case when mo.client='huiju' then '荟聚平台'
           when mo.client!='huiju' then '小程序平台'
               end as '平台',
       min(mo.paid_time) as 'min_time'
from mz_order mo where date(paid_time) between '{start_time}' and '{end_time}'
group by mo.member_id,平台) tmp1
left join (
select
       mo.member_id,
        case when mo.client='huiju' then '荟聚平台'
           when mo.client!='huiju' then '小程序平台'
               end as '平台',
       max(mo.paid_time) as'max_time'
from mz_order mo where date(paid_time) <'{start_time}'
group by mo.member_id,平台) tmp2
on tmp1.member_id=tmp2.member_id and tmp1.平台=tmp2.平台) tmp
where tmp.time_interval>=180
group by tmp.平台
'''
    number_people_awakened_on_platform_sql_h5=f'''
select
       tmp.平台,
       count(distinct member_id) as '唤醒人数'
from (
select
       tmp1.member_id,
       tmp1.min_time,
       tmp2.max_time,
       datediff(tmp1.min_time,tmp2.max_time) as 'time_interval',
       'h5平台' as '平台'
from (
select
       mo.member_id,
       min(from_unixtime(mo.paid_time)) as 'min_time'
from mao_order mo where from_unixtime(mo.paid_time) between '{start_time}' and '{end_time}'
group by mo.member_id) tmp1
left join (
select
       mo.member_id,
       max(from_unixtime(mo.paid_time)) as 'max_time'
from mao_order mo where from_unixtime(mo.paid_time)<'{start_time} 00:00:00'
group by mo.member_id) tmp2
on tmp1.member_id=tmp2.member_id) tmp
where tmp.time_interval>=180
'''
    df1=qf.data_fetcher_xiaochengxu(number_people_awakened_on_platform_sql_xiao)
    df2=qf.data_fetcher_h5(number_people_awakened_on_platform_sql_h5)
    number_people_awakened_on_platform=df1.append(df2)
    return number_people_awakened_on_platform

# 各品牌招新会员
def tab_11(start_time,end_time):
    number_brand_recruits_sql_xiao=f'''
select
       mcb.brand_cn_name as '品牌',
       case when modp.org_code='1019' then '1007/1019'
       WHEN modp.org_code='1007' then '1007/1019'
       else modp.org_code end  as '门店号',
       case WHEN modp.warehouse_name ='1007华强店自营' then'1007/1019华强店'
       WHEN modp.warehouse_name ='1019联营华强店' then'1007/1019华强店'
       WHEN modp.warehouse_name ='茂业天地华强北店-人气精选' then'1007/1019华强店'
       WHEN modp.warehouse_name ='茂业天地华强北店-国际美妆' then'1007/1019华强店'
       ELSE modp.warehouse_name END as'门店',
       count(distinct mo.member_id) as '招新人数',
       date_format(mo.paid_time,'%Y-%m') as 月
from mz_order mo inner join (
select
       mo.member_id,
       min(mo.paid_time) as 'min_paid_time'
from mz_order mo where date(mo.paid_time) between '{start_time}' and '{end_time}'
group by mo.member_id
having min(mo.paid_time) between '{start_time} 00:00:00' and '{end_time} 23:59:59') tmp
on mo.member_id=tmp.member_id and mo.paid_time=tmp.min_paid_time
left join mz_order_delivery_product modp on mo.order_no =modp.order_no
left join mz_product mp on mp.spu_no=modp.spu_no
left join mz_common_brand mcb on mcb.id=mp.brand_id
group by mcb.brand_cn_name,月
'''
    number_brand_recruits_sql_h5=f'''
select
       case when mop.brand_name='SKII' then 'SK-II'
       when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
       when mop.brand_name='茵肤莎' then '茵芙莎'
       when mop.brand_name='皇后的秘诀' then '后'
       when mop.brand_name='the history of whoo' then '后'
       when mop.brand_name='Make up forever' then '玫珂菲'
       when mop.brand_name='Coach' then '蔻驰'
       when mop.brand_name='BURBERRY' then '博柏利'
       ELSE mop.brand_name  end as '品牌',
       mo.sap_shop_id as '门店号',
       ms.name as '门店',
       count(distinct mo.member_id) as '招新人数',
       from_unixtime(mo.paid_time,'%Y-%m') as '月'
from mao_order mo inner join (
select
       mo.member_id,
       min(from_unixtime(mo.paid_time)) as 'min_paid_time'
from mao_order mo where date(from_unixtime(mo.paid_time)) between '{start_time}' and '{end_time}'
group by mo.member_id
having min(date(from_unixtime(mo.paid_time))) between '{start_time}' and '{end_time}') tmp
on tmp.member_id=mo.member_id and tmp.min_paid_time=from_unixtime(mo.paid_time)
left join mao_order_product mop on mo.id=mop.order_id
left join mao_shop ms on ms.id=mo.shop_id
group by mop.brand_name,月

'''
    df1=qf.data_fetcher_xiaochengxu(number_brand_recruits_sql_xiao)
    df2=qf.data_fetcher_h5(number_brand_recruits_sql_h5)
    number_brand_recruits_data=df1.append(df2)
    number_brand_recruits_data=number_brand_recruits_data.groupby(['品牌'],as_index=False)['招新人数'].sum()
    return number_brand_recruits_data

# 各品牌老会员数
def tab_12(start_time,end_time):
    number_old_brand_members_sql_xiao=f'''
select
       mcb.brand_cn_name as '品牌',
       case when modp.org_code='1019' then '1007/1019'
       WHEN modp.org_code='1007' then '1007/1019'
       else modp.org_code end  as '门店号',
       case WHEN modp.warehouse_name ='1007华强店自营' then'1007/1019华强店'
       WHEN modp.warehouse_name ='1019联营华强店' then'1007/1019华强店'
       WHEN modp.warehouse_name ='茂业天地华强北店-人气精选' then'1007/1019华强店'
       WHEN modp.warehouse_name ='茂业天地华强北店-国际美妆' then'1007/1019华强店'
       ELSE modp.warehouse_name END as'门店',
       count(distinct mo.member_id) as '老会员数',
       date_format(mo.paid_time,'%Y-%m') as 月
from mz_order mo inner join (
select
       mo.member_id,
       min(mo.paid_time) as 'min_paid_time'
from mz_order mo
where date(mo.paid_time)<'{end_time}'
group by mo.member_id
) tmp
on mo.member_id=tmp.member_id and mo.paid_time=tmp.min_paid_time
left join mz_order_delivery_product modp on mo.order_no =modp.order_no
left join mz_product mp on mp.spu_no=modp.spu_no
left join mz_common_brand mcb on mcb.id=mp.brand_id
group by mcb.brand_cn_name,月

'''
    number_old_brand_members_sql_h5=f'''
select
       case when mop.brand_name='SKII' then 'SK-II'
       when mop.brand_name='汤姆&middot;福特' then '汤姆福特'
       when mop.brand_name='茵肤莎' then '茵芙莎'
       when mop.brand_name='皇后的秘诀' then '后'
       when mop.brand_name='the history of whoo' then '后'
       when mop.brand_name='Make up forever' then '玫珂菲'
       when mop.brand_name='Coach' then '蔻驰'
       when mop.brand_name='BURBERRY' then '博柏利'
       ELSE mop.brand_name  end as '品牌',
       mo.sap_shop_id 门店号,
       ms.name 门店,
       count(distinct mo.member_id) as '老会员数',
       from_unixtime(mo.paid_time,'%Y-%m') as '月'
from mao_order mo inner join (
select
       mo.member_id,
       min(from_unixtime(mo.paid_time)) as 'min_paid_time'
from mao_order mo
where date(from_unixtime(mo.paid_time)) <='{end_time}'
group by mo.member_id
) tmp
on tmp.member_id=mo.member_id and tmp.min_paid_time=from_unixtime(mo.paid_time)
left join mao_order_product mop on mo.id=mop.order_id
left join mao_shop ms on ms.id=mo.shop_id
group by mop.brand_name,月

'''
    df1=qf.data_fetcher_xiaochengxu(number_old_brand_members_sql_xiao)
    df2=qf.data_fetcher_h5(number_old_brand_members_sql_h5)
    number_old_brand_members_data=df1.append(df2)
    number_old_brand_members_data=number_old_brand_members_data.groupby(['品牌'],as_index=False)['老会员数'].sum()
    return number_old_brand_members_data


if __name__ == '__main__':
    start_time='2022-1-1'
    end_time='2022-11-30'
    start_time_1 = '2021-1-1'
    end_time_1 = '2021-11-30'
    #彩妆，护肤，香水品牌销售数据
    tab1=tab_1(start_time,end_time)
    tab1.to_excel('../data/22年彩妆护肤香水各品牌销售数据.xlsx',index=False)
    print('tab1 done!')
    tab2=tab_1(start_time_1,end_time_1)
    tab2.to_excel('../data/21年彩妆护肤香水各品牌销售数据.xlsx',index=False)
    print('tab2 done!')
    # 集团品牌各门店销售数据
    tab3=tab_2(start_time,end_time)[2]
    tab3.to_excel('../data/22年集团品牌各门店销售数据.xlsx',index=False)
    print('tab3 done!')
    tab4 = tab_2(start_time_1,end_time_1)[2]
    tab4.to_excel('../data/21年集团品牌各门店销售数据.xlsx', index=False)
    print('tab4 done!')
    # 集团品牌销售数据
    tab5=tab_2(start_time,end_time)[0]
    tab5.to_excel('../data/22年集团品牌销售数据.xlsx',index=False)
    print('tab5 done!')
    tab6 = tab_2(start_time_1,end_time_1)[0]
    tab6.to_excel('../data/21年集团品牌销售数据.xlsx', index=False)
    print('tab6 done!')
    # 集团品牌各月销售数据
    tab7 = tab_2(start_time,end_time)[1]
    tab7.to_excel('../data/22年集团品牌各月销售数据.xlsx', index=False)
    print('tab7 done!')
    tab8 = tab_2(start_time_1,end_time_1)[1]
    tab8.to_excel('../data/21年集团品牌各月销售数据.xlsx', index=False)
    print('tab8 done!')
    #各品牌新老用户销售数据
    tab9=tab_3(start_time,end_time)
    tab9.to_excel('../data/22年各品牌新老用户销售数据.xlsx', index=False)
    print('tab9 done!')
    tab10 = tab_3(start_time_1, end_time_1)
    tab10.to_excel('../data/21年各品牌新老用户销售数据.xlsx', index=False)
    print('tab10 done!')
    #各平台销售数据
    tab11=tab_4(start_time, end_time)[0]
    tab11.to_excel('../data/22年各平台销售数据.xlsx', index=False)
    print('tab11 done!')
    tab12 = tab_4(start_time_1, end_time_1)[0]
    tab12.to_excel('../data/21年各平台销售数据.xlsx', index=False)
    print('tab12 done!')
    # #各月销售数据
    tab13=tab_4(start_time, end_time)[1]
    tab13.to_excel('../data/22年各月销售数据.xlsx', index=False)
    print('tab13 done!')
    tab14 = tab_4(start_time_1, end_time_1)[1]
    tab14.to_excel('../data/21年各月销售数据.xlsx', index=False)
    print('tab14 done!')
    # #各门店销售数据
    tab15=tab_5(start_time,end_time)[0]
    tab15.to_excel('../data/22年门店销售数据.xlsx', index=False)
    print('tab15 done!')
    tab16 = tab_5(start_time_1, end_time_1)[0]
    tab16.to_excel('../data/21年门店销售数据.xlsx', index=False)
    print('tab16 done!')
    # #各门店各月销售数据
    tab17 = tab_5(start_time, end_time)[1]
    tab17.to_excel('../data/22年门店各月销售数据.xlsx', index=False)
    print('tab17 done!')
    tab18 = tab_5(start_time_1, end_time_1)[1]
    tab18.to_excel('../data/21年门店各月销售数据.xlsx', index=False)
    print('tab18 done!')
    # #各平台新老用户消费数据
    tab19=tab_6(start_time,end_time)
    tab19.to_excel('../data/22年平台新老用户销售数据.xlsx', index=False)
    print('tab19 done!')
    tab20 = tab_6(start_time_1, end_time_1)
    tab20.to_excel('../data/21年平台新老用户销售数据.xlsx', index=False)
    print('tab20 done!')
    # #各品牌复购人数情况
    tab21=tab_7(start_time,end_time)
    tab21.to_excel('../data/22年各品牌复购情况.xlsx', index=False)
    print('tab21 done!')
    tab22 = tab_7(start_time_1, end_time_1)
    tab22.to_excel('../data/21年各品牌复购情况.xlsx', index=False)
    print('tab22 done!')
    # #各平台复购人数查询
    tab23 = tab_8(start_time,end_time)
    tab23.to_excel('../data/22年各平台复购情况.xlsx', index=False)
    print('tab23 done!')
    tab24=tab_8(start_time_1,end_time_1)
    tab24.to_excel('../data/21年各平台复购情况.xlsx',index=False)
    print('tab24 done!')
    # # 各品牌唤醒人数
    tab25=tab_9(start_time,end_time)
    tab25.to_excel('../data/22年各品牌唤醒人数.xlsx',index=False)
    print('tab25 done!')
    tab26=tab_9(start_time_1,end_time_1)
    tab26.to_excel('../data/21年各品牌唤醒人数.xlsx',index=False)
    print('tab26 done!')
    # # 各平台唤醒人数
    tab27=tab_10(start_time,end_time)
    tab27.to_excel('../data/22年各平台唤醒人数.xlsx',index=False)
    print('tab27 done!')
    tab28=tab_10(start_time_1, end_time_1)
    tab28.to_excel('../data/21年各平台唤醒人数.xlsx',index=False)
    print('tab28 done!')
    # # 各品牌招新人数
    tab29=tab_11(start_time,end_time)
    tab29.to_excel('../data/22年各品牌招新人数.xlsx',index=False)
    print('tab29 done!')
    tab30=tab_11(start_time_1,end_time_1)
    tab30.to_excel('../data/21年各品牌招新人数.xlsx',index=False)
    print('tab30 done!')
    # # 各品牌老会员数
    tab31=tab_12(start_time,end_time)
    tab31.to_excel('../data/22年各品牌老会员人数.xlsx',index=False)
    print('tab31 done!')
    tab32=tab_12(start_time_1, end_time_1)
    tab32.to_excel('../data/21年各品牌老会员人数.xlsx',index=False)
    print('tab32 done!')



