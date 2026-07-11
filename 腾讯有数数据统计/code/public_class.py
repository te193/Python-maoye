import pandas as pd
import numpy as np
import warnings
import os
import re
import gc
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')
qf=qfsql()

dic1_all={}
dic2_all={}
dic3_all={}
class GetData():
    def __init__(self,date1,date2,x):
        self.date1=date1
        self.date2=date2
        self.x=x

    def get_data_sql(self):
        sql_front = f'''
        select phone_num,page_name,event_type,event_id,params,date_format(from_unixtime(`timestamp`),'%y-%m-%d') as 'day' from {self.x}  where date(from_unixtime(`timestamp`))  between '{self.date1}' and '{self.date2}' and phone_num!=0;
        '''
        sql_order_payment=f'''
        select distinct(order_no) as 'order_no',payment_result from mz_event_payment_report where date(created_at) between '{self.date1}' and '{self.date2}'
        '''
        sql_create_order=f'''
        select count(distinct member_id) from mz_order where date(created_at) etween '{self.date1}' and '{self.date2}'
        '''

        print('取出原始数据')
        if os.path.exists(f'../data/data_font-{self.date1}.pkl'):
            print('开始读取原始数据')
            data_font = pd.read_pickle(f'../data/data_font-{self.date1}.pkl')
            data_font['phone_num'] = data_font['phone_num'].apply(str)
            data_font.fillna('a', inplace=True)
            print('原始数据读取完毕！！')
        else:
            print('从数据库中查询数据')
            data_font = qf.data_fetcher_maidian(sql_front,chunksize=100000)
            print('开始保存数据！！')
            # data_font.to_pickle(f'../data/data_font-{self.date1}.pkl')
            print('数据保存完成！！！')
        data_order_payment = qf.data_fetcher_maidian(sql_order_payment)
        data_create_order = qf.data_fetcher_maidian(sql_create_order)
        return data_font,data_order_payment,data_create_order


    # 获取电话号码
    # 按照天进行统计汇总
    # def get_data_phone_num(self,df1):
    #     df2=df1.groupby('day').agg({'phone_num':pd.Series.nunique})
    #     num=df2['phone_num'].sum()
    #     df3=df1.groupby(['phone_num','day'])[['page_name']].count()
    #     df3=df3.reset_index().drop('page_name',axis=1)
    #     return df3,num
    #
    def get_data_phone_num(self,df1):
        df2 = pd.DataFrame(df1['phone_num'].unique())
        df2.columns = ['phone_num']
        num = df2.shape[0]
        return df2,num

    # 正则匹配数据
    def get_data_re(self,df1,params='xpath',page_name='',event_id=''):
        if page_name!='' and event_id!='':
            df1 = df1[(df1['page_name'] == page_name) & (df1['event_id'] == event_id)]
        elif page_name!='' and event_id == '':
            df1 = df1[(df1['page_name'] == page_name)]
        elif event_id!='' and page_name == '':
            df1=df1[(df1['event_id'] == event_id)]
        if df1.shape[0] !=0:
            df1[params] = df1['params'].map(lambda x: re.findall(f'.*?"{params}":"(.*?)".*?', x))
            df2 = df1[df1[params].map(lambda x: len(x) > 0)]
            df2[params] = df2[params].map(lambda x: x[0])
            self.remove_memory(df1)
            return df2
        else:
            df1[params]='nan'
            return df1


    # 正则匹配页面跳转方法
    def get_data_re_xpath(self,df1,params=''):
        df1['temp']=df1['xpath'].map(lambda x:re.search(params,x))
        df1.fillna('b',inplace=True)
        df2=df1[df1['temp']!='b']
        return df2



    # 获取第一个页面
    def get_data_first(self,df1,page_name='index',event_id=''):
        if event_id=='':
            # 获取首页用户数据
            df_first=df1[df1['page_name']==page_name]
        else:
            df_first = df1[(df1['page_name'] == page_name)&(df1['event_id']==event_id)]
        df_first_phone,num=self.get_data_phone_num(df_first)
        return df_first_phone,num





    # 页面跳转方法
    def get_data_xpath(self,df1,df2,path='',page_name='goods_detail'):
        if df2.shape[0]!=0:
            df_merge=pd.merge(df1,df2,on=['phone_num','day'],how='inner')
            self.remove_memory(df1)
            df_merge=df_merge[df_merge['page_name']==page_name]
            # 调用正则方法
            df_merge_xpath=self.get_data_re(df_merge,params='xpath')
            df_merge_xpath=self.get_data_re_xpath(df_merge_xpath,params=path)
            df_merge_xpath,num=self.get_data_phone_num(df_merge_xpath)
            return df_merge_xpath,num
        else:
            return df2,0


    # 页面点击方法
    def get_data_click(self,df1,df2,click_thing='',page_name='goods_detail'):
        df_merge = pd.merge(df1, df2, on=['phone_num','day'], how='inner')
        self.remove_memory(df1)
        df_merge = df_merge[df_merge['page_name'] == page_name]
        df_merge_click = df_merge[df_merge['event_id'] == click_thing]
        df_merge_click_phone,num=self.get_data_phone_num(df_merge_click)
        return df_merge_click_phone,num


    # 支付成功方法
    def get_data_pay_refund(self,df1,df2,df3,page_name='',params='',event_id=''):
        if df2.shape[0] !=0:
            df_merge = pd.merge(df1, df2, on=['phone_num','day'], how='inner')
            self.remove_memory(df1)
            df_merge_order_no=self.get_data_re(df_merge,params=params,page_name=page_name,event_id=event_id)
            df_merge_order_no_merge = pd.merge(df_merge_order_no,df3,left_on=params,right_on='order_no', how='inner')
            df_merge_order_no_merge=df_merge_order_no_merge[df_merge_order_no_merge['payment_result']=='success']
            df_merge_order_no_pay,num = self.get_data_phone_num(df_merge_order_no_merge)
            return df_merge_order_no_pay,num
        else:
            return df2,0

    # 退款订单方法(订单号连接）
    def get_data_refund_1(self,df1,df2,page_name='',event_id='',num=1):
        if num==1:
            df2.drop('day',axis=1,inplace=True)
        df_merge = pd.merge(df1, df2, on=['phone_num'], how='inner')
        self.remove_memory(df1)
        df_merge_refund=df_merge[(df_merge['page_name']=='refund_all_goods')|(df_merge['page_name']=='refund_one_good')]
        df_merge_type1=self.get_data_re(df_merge_refund,params='sncode',event_id='prepare_refund')
        df_merge_type2 = self.get_data_re(df_merge, params='sncode', page_name='confirm_order', event_id='click_and_pay')
        df_merge_type2.drop(['day','phone_num','page_name'], axis=1, inplace=True)
        df_merge_type=pd.merge(df_merge_type1,df_merge_type2,on=['sncode'],how='inner')
        if num==1:
            df_merge_type_phone,num=self.get_data_phone_num(df_merge_type)
            return df_merge_type_phone,num
        else:
            df3 = df_merge_type.groupby('day').agg({'sncode': pd.Series.nunique})
            num = df3['sncode'].sum()
            return num


    # 退款订单方法（单独页面）
    def get_data_refund(self,df1,df2):
        df_merge=pd.merge(df1, df2, on=['phone_num','day'], how='inner')
        self.remove_memory(df1)
        df_merge_refund = df_merge[(df_merge['page_name'] == 'refund_all_goods') | (df_merge['page_name'] == 'refund_one_good')]
        df_merge_type_phone, num = self.get_data_phone_num(df_merge_refund)
        return df_merge_type_phone,num










    # 获取各广告位点击
    def ad_click(self,df1,df2,advertising='',num_=1):
        df1=df1[df1['event_id']=='ad_click']
        df_ad_code=self.get_data_re(df1,params='advertising_code')
        df2=df2[df2['advertising_position_code']==advertising][['advertising_code']]
        df_ad_code_advertising=df_ad_code[df_ad_code['advertising_code'].map(lambda x : x in df2['advertising_code'].values.tolist())]
        df_ad_code_phone_num,num=self.get_data_phone_num(df_ad_code_advertising)
        if num_==1:
            return df_ad_code_phone_num,num
        else:
            return df_ad_code_advertising.shape[0]


    def remove_memory(self,object_1):
        del object_1
        gc.collect()



