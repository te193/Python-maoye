import pandas as pd
import os
import re
import datetime
import warnings
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')

qf=qfsql()

def get_time():
    time_now=datetime.datetime.now()
    time_yesterday=time_now-datetime.timedelta(1)
    month = time_yesterday.month
    if month < 10:
        month='0'+str(month)
    else:
        month=month
    time_yesterday=time_yesterday.strftime('%Y-%m-%d')
    return time_yesterday,month

def get_sql():
    date_time,month=get_time()
    sql_font=f'''
    select 
    mefr.phone_num ,
    mefr.page_name ,
    mefr.params 
    from mz_event_front_report_2022{month} mefr where date(from_unixtime(mefr.`timestamp`)) between '{date_time}' and '{date_time}'
    and mefr.phone_num !=0
    and page_name ='goods_detail'
    '''
    sql_member='''
    select id,mobile from mz_member mm 
    '''
    sql_spu_order=f'''
    select 
    mo.member_id ,
    modp.spu_no ,
    mo.paid_status 
    from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no 
    where date(mo.paid_time) between '{date_time}' and '{date_time}'
    '''

    sql_cart = f'''
    select 
    mc.member_id ,
    case when mc.spu_no=' ' then mc.target_no else mc.spu_no end as 'spu_no',
    mc.nums 
    from mz_cart mc where date(created_at) between '{date_time}' and '{date_time}'
    and mc.pid=0
    '''

    sql_collection=f'''
    select 
    mc.member_id ,
    mc.spu_no ,
    case when mc.status =0 then 1 else status end 'status'
    from mz_collection mc where date(mc.created_at) between '{date_time}' and '{date_time}'
    '''

    sql_product='''
    select 
    mp.spu_no ,
    mp.name as 'product_name',
    mcb.id as 'brand_id',
    mcb.brand_cn_name  as 'brand_name',
    mpc.id  as'third_cat_id',  
    ifnull (mpc2.id,mpc.id ) as'second_cat_id' , 
    ifnull (mpc3.id, (IFNULL(mpc2.id,mpc.id)) )as'first_cat_id',
    ifnull (mpc3.title, (IFNULL(mpc2.title,mpc.title)) )as'first_cat_id'
    from mz_product mp 
    left join mz_common_brand mcb on mp.brand_id= mcb.id 
    left join mz_product_category mpc on mpc.id=mp.cat_id 
    left join mz_product_category mpc2 on mpc.pid =mpc2.id 
    left join mz_product_category mpc3 on mpc2.pid= mpc3.id
    '''

    df_font=qf.data_fetcher_maidian(sql_font)
    df_member=qf.data_fetcher_xiaochengxu(sql_member)
    df_order=qf.data_fetcher_xiaochengxu(sql_spu_order)
    df_cart=qf.data_fetcher_xiaochengxu(sql_cart)
    df_collection=qf.data_fetcher_xiaochengxu(sql_collection)
    df_product=qf.data_fetcher_xiaochengxu(sql_product)
    return df_font,df_member,df_order,df_cart,df_collection,df_product

def get_data_re(df1,params='spu_no'):
    if df1.shape[0] !=0:
        df1[params] = df1['params'].map(lambda x: re.findall(f'.*?"{params}":"(.*?)".*?', x))
        df2 = df1[df1[params].map(lambda x: len(x) > 0)]
        df2[params] = df2[params].map(lambda x: x[0])
        return df2
    else:
        df1[params]='nan'
        return df1



def data_clearn():
    df_font,df_member,df_order,df_cart,df_collection,df_product=get_sql()
    # 商品数据本地化
    # df_product.to_csv('../data/product_test.csv',index=False)
    # 正则匹配商品sp码，方便后面进行数据比配
    df_font=get_data_re(df_font)
    # 合并统计每个用户访问的商品次数
    df_font= df_font.groupby(['phone_num', 'spu_no'], as_index=False)[['page_name']].count()
    df_font.columns = ['phone_num', 'spu_no', 'view_count']
    # 与人数订单表进行合并匹配member_id
    df_view=pd.merge(df_font,df_member,left_on='phone_num',right_on='mobile',how='left')
    df_view.reset_index(inplace=True)
    df_view['index']=df_view['index'] + 1
    df_view=df_view[['index','id','phone_num','spu_no','view_count']]
    # 重命名列名
    df_view.rename(columns={'id':'member_id','index':'id'},inplace=True)
    # 合并订单表，判断商品购买状态
    df_view_order=pd.merge(df_view,df_order,on=['member_id','spu_no'],how='left')
    # 合并购物车表，判断商品添加购物车状态
    df_view_order_cart = pd.merge(df_view_order,df_cart,on=['member_id','spu_no'],how='left')
    # 合并收藏表，判断商品收藏状态
    df_view_order_cart_collection=pd.merge(df_view_order_cart,df_collection,on=['member_id','spu_no'],how='left')
    df_view_order_cart_collection.fillna('0',inplace=True)
    # 将购物车的添加状态全部改成0和1
    df_view_order_cart_collection['nums'][df_view_order_cart_collection['nums']!='0']=1
    # 添加数据统计日期
    df_view_order_cart_collection['created_at']=get_time()[0]
    df_view_order_cart_collection.rename(columns={'nums':'add_cart_status','status':'collection_status'},inplace=True)
    df_view_order_cart_collection.to_csv('../data/test01.csv',index=False)






if __name__ == '__main__':
    data_clearn()