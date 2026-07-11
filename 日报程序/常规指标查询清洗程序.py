import pandas as pd
from Sql.qfsql import qfsql
from sqlalchemy import create_engine
from new_member import get_data_newmember
import warnings
import os
import datetime

qf=qfsql()
conn = create_engine('mysql+pymysql://hanswang:J5fj72ImdbfKtjB8nl1BnvWJE8W3Wq@rm-bp1v5ihz793i9h1391o.mysql.rds.aliyuncs.com:3306/mlh_data?charset=utf8')
class GetData():
    # 获取当前时间前一天的日期
    def get_time(self):
        # 定义时间
        dt = datetime.datetime.now().date()
        # 当前时间的前一天
        date = dt + datetime.timedelta(-1)
        return date
    # 小程序sql宽表语句
    def get_sql_xiao(self,num=1):
        # 宽表sql
        s1=''' select
        o.id,
        d.order_no,
        o.member_id,
        d.product_name,
        d.sap_Ean11,
        case when d.org_code='1019' then '1007/1019' 
        WHEN d.org_code='1007' then '1007/1019' 
        else d.org_code end  as 'org_code',
        case WHEN d.warehouse_name ='1007华强店自营' then'1007/1019华强店'
        WHEN d.warehouse_name ='1019联营华强店' then'1007/1019华强店'
        ELSE d.warehouse_name END as'org_name',  
        case when d.sap_brand_name='sk-ii' then 'SKII' 
        when d.sap_brand_name='汤姆&middot;福特' then '汤姆福特'
        when d.sap_brand_name='茵芙莎' then '茵肤莎'
        when d.sap_brand_name='皇后的秘诀' then '后'
        when d.sap_brand_name='the history of whoo' then '后' 
        when d.sap_brand_name='Make up forever' then '玫珂菲'
        ELSE d.sap_brand_name  end as 'brand_name',
        mpc1.title  as'three_cat',  
        ifnull (mpc2.title,mpc1.title ) as'two_cat' , 
        ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'one_cat',
        d.original_price*d.quantity as 'old_price',
        d.amount as 'amount', 
        d.quantity as'quantity',
        o.delivery_type,
        o.client,
        o.paid_time,
        year(o.paid_time) as 'year',
        date_format(o.paid_time,'%Y-%m') as 'month',
        date_format(o.paid_time,'%y-%m-%d') as 'day'
        -- day(o.paid_time)
        from mz_order o 
        inner join mz_order_delivery_product d on d.order_no=o.order_no
        left join mz_organization g on d.org_code=g.org_code
        left join mz_product mp on mp.spu_no=d.spu_no
        left join mz_product_category mpc1 on mp.cat_id=mpc1.id
        left join mz_product_category mpc2 on mpc2.id=mpc1.pid
        left join mz_product_category mpc3 on mpc3.id=mpc2.pid  '''
        # 退款不待时间
        s2='''and d.id not in (
        select distinct d.id
        from mz_order_product_refund r
        inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
        inner join mz_order o on d.order_no=o.order_no
        where r.audit_status=80
        )'''
        # 时间字符串
        s3=f'''where date(o.paid_time) between '{self.get_time()}' and '{self.get_time()}'
    '''
        # 退款带时间
        s4=f'''    and d.id not in (
        select distinct d.id
        from mz_order_product_refund r
        inner join mz_order_delivery_product d on r.order_product_no=d.order_product_no
        inner join mz_order o on d.order_no=o.order_no
        where date(o.paid_time between) '{self.get_time()}' and '{self.get_time()}'
        and date(r.updated_at between) '{self.get_time()}' and '{self.get_time()}'
        where r.audit_status=80
        )'''

        if num==1:
            sql1=s1
            return sql1
        elif num==2:
            sql12=s1+'\n'+s2
            return sql12
        elif num==3:
            sql3=s1+'\n'+s3
            return sql3
        else:
            sql4=s1+'\n'+s3+s4
            return sql4

    # h5sql宽表语句
    def get_sql_h5(self,num=1):
        # 宽表sql
        s1='''select 
        o.id,
        o.order_no,
        o.member_id,
        p.product_name,
        p.sap_Ean11,
        case when o.sap_shop_id='1019' then '1007/1019' 
        WHEN o.sap_shop_id='1007' then '1007/1019' 
        else o.sap_shop_id end  as 'org_code',
        case WHEN g.name ='华强北店-人气精选' then'1007/1019华强店'  
        ELSE  g.name END as'org_name',  
        case when p.brand_name='SK-II' then 'SKII' 
        when p.brand_name='汤姆&middot;福特' then '汤姆福特'
        when p.brand_name='茵芙莎' then '茵肤莎' 
        when p.brand_name='皇后的秘诀' then '后'
        when p.brand_name='the history of whoo' then '后' 
        when p.brand_name='Make up forever' then '玫珂菲'
        ELSE p.brand_name  end as 'brand_name',
        mpc1.title  as'three_cat', 
        ifnull (mpc2.title,mpc1.title ) as'two_cat' , 
        ifnull (mpc3.title, (IFNULL(mpc2.title,mpc1.title)) )as'one_cat',
        p.old_price*p.quantity as 'old_price',
        p.amount as 'amount',
        p.quantity as'quantity',
        o.delivery_type,
        'h5' as 'client',
        from_unixtime(o.paid_time) as 'paid_time',
        year(from_unixtime(o.paid_time)) as 'year',
        date_format(from_unixtime(o.paid_time),'%Y-%m') as 'month',
        date_format(from_unixtime(o.paid_time),'%y-%m-%d') as 'day'
        from mao_order o 
        inner join mao_order_product p on p.order_id=o.id
        left join mao_shop g on g.id=o.shop_id
        left join mao_product_category mpc1 on mpc1.id=p.cat_id
        left join mao_product_category mpc2 on mpc2.id=mpc1.pid
        left join mao_product_category mpc3 on mpc3.id=mpc2.pid'''
        # 退款不带时间
        s2='''and p.id not in (
        select distinct p.id
        from mao_order o
        inner join mao_order_product p on p.order_id=o.id 
        inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
        where l.status in ('2','5'))'''
        # 时间字符串
        s3=f'''where date(from_unixtime(o.paid_time)) between  '{self.get_time()}' and '{self.get_time()}'
        '''
        # 退款带时间
        s4=f'''and p.id not in (
        select distinct p.id
        from mao_order o
        inner join mao_order_product p on p.order_id=o.id 
        inner join mao_order_product_apply_refund_log l on p.id=l.order_product_id
        where date(l.audit_at) between  '{self.get_time()}' and '{self.get_time()}'
        and date(from_unixtime(o.paid_time)) between '{self.get_time()}' and '{self.get_time()}'
        and l.status in ('2','5'))'''
        if num==1:
            sql1=s1
            return sql1
        elif num==2:
            sql12=s1+'\n'+s2
            return sql12
        elif num==3:
            sql3=s1+'\n'+s3
            return sql3
        else:
            sql4=s1+'\n'+s3+s4
            return sql4

    # 优惠券情况sql语句
    def get_sql_coupon(self):
        slq_coupon=f'''select
        c.coupon_code,
        c.name,
        grant_num,
        receive_num,
        use_order_id,
        mc.member_id,
        d.original_price*d.quantity as 'old_price',
        d.amount,
        mc.use_time
        from mz_coupon c left join (select coupon_code,member_id,use_order_id,created_at,use_time from mz_member_coupon where use_time is not null and date(use_time) between '{self.get_time()}' and '{self.get_time()}') mc on c.coupon_code=mc.coupon_code
        left join mz_order o on mc.use_order_id=o.id 
        left join mz_order_delivery_product d on o.order_no=d.order_no
        where date(receive_start_time) between '{self.get_time()}' and '{self.get_time}' 
        '''

    # 会员数据
    def get_sql_brand_newmember(self):
        return get_data_newmember(self.get_time())



    # 快递订单和自提订单单独拿出来进行汇总
    def get_data_for_fright(self,data1,num=1):
        if num==1:
            data1_xiao = data1[(data1['delivery_type'] == 2) & (data1['client'] != 'h5')]
            data1_h5=data1[(data1['delivery_type']!=4)&(data1['client']=='h5')]
            return pd.concat((data1_xiao,data1_h5))
        elif num==2:
            data1_xiao = data1[(data1['delivery_type'] == 1) & (data1['client'] != 'h5')]
            data1_h5 = data1[(data1['delivery_type'] == 4) & (data1['client'] == 'h5')]
            return pd.concat((data1_xiao, data1_h5))





# 清洗数据程序
class ClearnData():
    def __init__(self):
        self.get_data=GetData()

    # 获取数据
    def get_data_original(self,sql_xiao='',sql_h5=''):
        if sql_xiao!='' and sql_h5=='':
            data1=qf.data_fetcher_xiaochengxu(sql_xiao)
            return data1
        elif sql_xiao=='' and sql_h5!='':
            data2=qf.data_fetcher_h5(sql_h5)
            return data2
        else:
            data1=qf.data_fetcher_xiaochengxu(sql_xiao)
            data2=qf.data_fetcher_h5(sql_h5)
            return pd.concat((data1,data2))


    # 按照某一字段对数据进行一个汇总处理
    def clearn_data_collect(self,field=['brand_name'],num1=3,dic={}):
        data1=self.get_data_original(sql_xiao=self.get_data.get_sql_xiao(num1),sql_h5=self.get_data.get_sql_h5(num1))
        data2 = data1.groupby(field, as_index=False).agg(dic)
        data3=self.get_data.get_data_for_fright(data1)
        data3_fright_order = data3.groupby(field, as_index=False).agg({'order_no': pd.Series.nunique})
        data3_fright_order.rename(columns={'order_no':'order_no_kuai'},inplace=True)
        data4=self.get_data.get_data_for_fright(data1,num=2)
        data4_fright_order = data4.groupby(field, as_index=False).agg({'order_no': pd.Series.nunique})
        data4_fright_order.rename(columns={'order_no':'order_no_ziti'},inplace=True)
        data_order=pd.merge(data2,data3_fright_order,on=field,how='left')
        data_order=pd.merge(data_order,data4_fright_order,on=field,how='left')
        data_order['created_at']=self.get_data.get_time()
        data_order=data_order.fillna(0)
        return data_order







class SaveData():
    def __init__(self):
        self.data=ClearnData()


    def brand_name_data(self):
        dic1={'old_price': 'sum','amount': 'sum','quantity': 'sum','member_id': pd.Series.nunique,'order_no': pd.Series.nunique}
        data1=self.data.clearn_data_collect(dic=dic1)
        # data1.to_sql('product_cat_brand_org_data', con=conn, if_exists='append', index=False)
        return data1

    def org_code_data(self):
        dict1={'org_name':'min','old_price': 'sum','amount': 'sum','quantity': 'sum','member_id': pd.Series.nunique,'order_no': pd.Series.nunique}
        data1=self.data.clearn_data_collect(field=['org_code'],dic=dict1)
        return data1


    def month_data(self):
        dict1={'old_price': 'sum','amount': 'sum','quantity':'sum','member_id':pd.Series.nunique,'order_no': pd.Series.nunique}
        data1=self.data.clearn_data_collect(field=['month'],dic=dict1,num1=2)
        return data1

    def brand_org_data(self):
        dict1={'org_name':'min','old_price': 'sum','amount': 'sum','quantity':'sum','member_id':pd.Series.nunique,'order_no': pd.Series.nunique}
        data1=self.data.clearn_data_collect(field=['brand_name','org_code'],dic=dict1)
        return data1

    def cat_data(self):
        pass












if __name__ == '__main__':
    get_data=GetData()
    save_data=SaveData()
    # print(get_time())
    # print(get_sql(4))
    # print(get_sql_h5(3))
    # print(get_data_newmember(get_data.get_time()))
    # print(save_data.brand_name_data())
    # print(save_data.org_code_data())
    print(save_data.brand_org_data())
    pass

