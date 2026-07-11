import pandas as pd
import numpy as np
import warnings
import re
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')
qf=qfsql()



class Data_loader():
    # 首页uv
    def index_uv(self,start_time,end_time,month,page_name='index'):
        sql_index_uv=f'''
        select count(distinct phone_num)from mz_event_front_report_2022{month} where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'
        and page_name='{page_name}'
        and phone_num!=0
        '''
        num=qf.data_fetcher_maidian(sql_index_uv)
        print('首页uv done')
        return num

    # 活动页uv
    def activity_uv(self,start_time,end_time,activity_id,month):
        sql_activity_uv=f'''
        select count(distinct phone_num)from mz_event_front_report_2022{month} where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'
        and page_name='activity'
        # and params like '%activity,goods_detail'
        and phone_num!=0
        and params like '%"id":"{activity_id}"%'
        '''
        print(f'{activity_id}活动页uv done')
        return qf.data_fetcher_maidian(sql_activity_uv)

    def category_uv(self,start_time,end_time,model_id,month):
        sql_activity_uv =f'''
        select count(distinct phone_num) from mz_event_front_report_2022{month} mefr where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'
        and event_id='click_category_entrance'
        and phone_num!=0
        and params like '%"id":%"{model_id}"%'
        '''
        print(f'{model_id}活动页uv done')
        return qf.data_fetcher_maidian(sql_activity_uv)

    # 首页跳转商详页uv
    def index_goods_detail_uv(self,start_time,end_time,month):
        sql_index_goods_detail_uv=f'''select count(distinct phone_num) from mz_event_front_report_2022{month} where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'and page_name='goods_detail'and '''+'''
        params like '%index,goods_detail"}'
        and phone_num!=0'''
        print('首页跳转uv done')
        return qf.data_fetcher_maidian(sql_index_goods_detail_uv)

    # 活动页跳转商详页uv
    def activity_goods_detail_uv(self,start_time,end_time,activity_id,month):
        sql_activity_goods_detail_uv=f'''
        select count(distinct phone_num)from mz_event_front_report_2022{month} where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'
        and page_name='goods_detail'
        and ''' +'''
        params like '%activity,goods_detail"}'
        and phone_num!=0'''+f'''
        and phone_num in (select distinct phone_num from mz_event_front_report_2022{month} where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'
        and page_name='activity'
        and phone_num!=0
        and params like '%"id":"{activity_id}"%')'''
        print('活动页跳转uv done')
        return qf.data_fetcher_maidian(sql_activity_goods_detail_uv)

    # 根据spu获取订单数与销售金额
    def spu_amount(self, spu_no,start_time,end_time):
        sql_amount = f'''
        select spu_no,sum(amount),count(distinct mo.member_id) as 'member_number' from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
        where date(mo.created_at) between '{start_time}' and '{end_time}'
        and modp.spu_no='{spu_no}'
        '''
        data_amount = qf.data_fetcher_xiaochengxu(sql_amount)
        return data_amount


    # 获取每个导航栏页面的gmv与下单用户数
    def category_entrance_amount(self,start_time,end_time,activity_id,title):
        sql_entrance_amount = f'''
        select content from mz_custom_activity_module where custom_activity_id='{activity_id}'
        and title='{title}' and status=1 and content regexp 'spu_no'
        '''
        data_spu_1 = qf.data_fetcher_xiaochengxu(sql_entrance_amount)
        data_1 = pd.DataFrame()
        for i in data_spu_1['content'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?', x))[0]:
            data_1 = data_1.append(self.spu_amount(i,start_time,end_time))
        data_1.dropna(inplace=True)
        return data_1['sum(amount)'].sum(),data_1['member_number'].sum()

    # 商详下单uv
    def goods_detail_uv(self,start_time,end_time,month):
        sql_goods_detail_uv=f'''
        select count(distinct phone_num) from mz_event_front_report_2022{month} where date(from_unixtime(timestamp)) between '{start_time}' and '{end_time}'
        and page_name='confirm_order'
        and params like '%goods%'
        '''
        data_goods_confirm_order=qf.data_fetcher_maidian(sql_goods_detail_uv)
        return data_goods_confirm_order

    def renqi_amount(self,start_time,end_time):
        sql_amount=f'''
        select sum(amount),count(distinct modp.member_id) as 'member_number' from mz_order mo left join mz_order_delivery_product modp on mo.order_no =modp.order_no
        where date(mo.created_at) between '{start_time}' and '{end_time}'
        and modp.sap_Ean11='10031'
        '''
        data_1=qf.data_fetcher_xiaochengxu(sql_amount)
        return data_1

    def spu_no_uv(self,start_time,end_time,activity_id,title):
        sql_entrance_amount = f'''
               select content from mz_custom_activity_module where custom_activity_id='{activity_id}'
               and title='{title}'
               '''
        sql_spu_no_uv=f'''
            select  member_id,spu_no from recommend_data where date(time) between '{start_time}' and '{end_time}' and type=1 
        '''
        data_spu_1 = qf.data_fetcher_xiaochengxu(sql_entrance_amount)
        data_spu_view=qf.data_fetcher_analyse(sql_spu_no_uv)
        dic1={}
        j=0
        for i in data_spu_1['content'].map(lambda x: re.findall('.*?"spu_no":"(.*?)".*?', x))[0]:
            dic1[j]=i
            j+=1
        data_1 = pd.DataFrame(dic1,index=['spu_no']).T
        data_2=pd.merge(data_1,data_spu_view,on=['spu_no'],how='inner')

        return len(data_2['member_id'].unique())