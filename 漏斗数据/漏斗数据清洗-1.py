import pandas as pd
import numpy as np
import warnings
import os
import re
import threading
import time
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')
qf=qfsql()

dic1_all={}
dic2_all={}
dic3_all={}
date1='2022-3-1'
date2='2022-3-1'
class GetData():
    def get_data_sql(self):
        sql_front = f'''
        select phone_num,page_name,event_type,event_id,params,from_unixtime(`timestamp`) as 'front_time' from mz_event_front_report_202203 where date(from_unixtime(`timestamp`))  between '{date1}' and '{date2}' and phone_num!=0;
        '''
        sql_order_payment=f'''
        select distinct(order_no) as 'order_no',payment_result from mz_event_payment_report where date(created_at) between '{date1}' and '{date2}'
        '''
        print('取出原始数据')
        if os.path.exists(f'./data/data_font{date1}.csv'):
            data_font = pd.read_csv(f'./data/data_font{date1}.csv', encoding='utf8', engine='python')
            data_font['phone_num'] = data_font['phone_num'].apply(str)
            data_font.fillna('a', inplace=True)
        else:
            data_font = qf.data_fetcher_maidian(sql_front,chunksize=100000)
            data_font.to_csv(f'./data/data_font-{date1}.csv', encoding='utf8')
        data_order_payment = qf.data_fetcher_maidian(sql_order_payment)
        return data_font,data_order_payment

    # 获取电话号码
    def get_data_phone_num(self,df1):
        df2 = pd.DataFrame(df1['phone_num'].unique())
        df2.columns = ['phone_num']
        num = df2.shape[0]
        return df2,num

    # 正则匹配数据
    def get_data_re(self,df1,params='xpath',page_name='',event_id=''):
        if page_name!='' and event_id!='':
            df1 = df1[(df1['page_name'] == page_name) & (df1['event_id'] == event_id)]
        elif page_name!='':
            df1 = df1[(df1['page_name'] == page_name)]
        if df1.shape[0] !=0:
            df1[params] = df1['params'].map(lambda x: re.findall(f'.*?"{params}":"(.*?)".*?', x))
            df2 = df1[df1[params].map(lambda x: len(x) > 0)]
            df2[params] = df2[params].map(lambda x: x[0])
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


    # 首页页面点击方法
    def get_data_click_first(self,df1,event_id1='',event_id2='',event_id3=''):
        df1=df1[(df1['event_id']==event_id1)|(df1['event_id']==event_id2)|(df1['event_id']==event_id3)]
        df_click_first,num=self.get_data_phone_num(df1)
        return df_click_first,num



    # 页面跳转方法
    def get_data_xpath(self,df1,df2,path='',page_name='goods_detail',num=1):
        if df2.shape[0]!=0:
            df_merge=pd.merge(df1,df2,on='phone_num',how='inner')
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
        df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
        df_merge = df_merge[df_merge['page_name'] == page_name]
        df_merge_click = df_merge[df_merge['event_id'] == click_thing]
        df_merge_click_phone,num=self.get_data_phone_num(df_merge_click)
        return df_merge_click_phone,num


    # 页面点击方法spu_no
    def get_data_click1(self,df1,df2,page_name1='goods_detail',page_name2='',click_thing1='viewAppear',click_thing2=''):
        df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
        df_merge_spu_no1=self.get_data_re(df_merge,params='spu_no',page_name=page_name1,event_id=click_thing1)
        df_merge_spu_no2=self.get_data_re(df_merge,params='spu_no',page_name=page_name2,event_id=click_thing2)
        df_merge_spu_no=pd.merge(df_merge_spu_no1,df_merge_spu_no2,on=['phone_num','spu_no'],how='inner')
        df_merge_click_phone,num=self.get_data_phone_num(df_merge_spu_no)
        return df_merge_click_phone,num

    # 提交订单方法
    def get_data_confirm_order(self,df1,df2,path=''):
        df_path=self.get_data_xpath(df1,df2,path=path,page_name='confirm_order')[0]
        df_merge = pd.merge(df1, df_path, on='phone_num', how='inner')
        df_merge_type=self.get_data_re(df_merge,params='sncode',page_name='confirm_order',event_id='click_and_pay')
        df_merge_type_phone,num = self.get_data_phone_num(df_merge_type)
        return df_merge_type_phone,num

    # 提交订单方法 spu_no
    def get_data_confirm_order1(self,df1,df2,type='goods',page_name='',event_id=''):
        df_merge = pd.merge(df1,df2, on='phone_num', how='inner')
        df_merge_type1=self.get_data_re(df_merge,params='spu_no',page_name='confirm_order',event_id='viewAppear')
        df_merge_type2=self.get_data_re(df_merge,params='spu_no',page_name=page_name,event_id=event_id)
        df_merge_type=pd.merge(df_merge_type1,df_merge_type2,on=['phone_num','spu_no'],how='inner')
        df_merge_type = self.get_data_re(df_merge_type, params='type')
        df_merge_type = df_merge_type[df_merge_type['type'] == type]
        df_merge_type_phone,num = self.get_data_phone_num(df_merge_type)
        return df_merge_type_phone,num

    # 支付成功方法
    def get_data_pay_refund(self,df1,df2,df3,page_name='',params='',event_id=''):
        if df2.shape[0] !=0:
            df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
            df_merge_order_no=self.get_data_re(df_merge,params=params,page_name=page_name,event_id=event_id)
            df_merge_order_no_merge = pd.merge(df_merge_order_no,df3,left_on=params,right_on='order_no', how='inner')
            df_merge_order_no_merge=df_merge_order_no_merge[df_merge_order_no_merge['payment_result']=='success']
            df_merge_order_no_pay,num = self.get_data_phone_num(df_merge_order_no_merge)
            return df_merge_order_no_pay,num
        else:
            return df2,0

    # 退款订单方法(订单号连接）
    def get_data_refund_1(self,df1,df2,page_name='',event_id=''):
        df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
        df_merge_refund=df_merge[(df_merge['page_name']=='refund_all_goods')|(df_merge['page_name']=='refund_one_goods')]
        df_merge_type1=self.get_data_re(df_merge_refund,params='order_no')
        df_merge_type2 = self.get_data_re(df_merge, params='order_no', page_name=page_name, event_id=event_id)
        df_merge_type=pd.merge(df_merge_type1,df_merge_type2,on=['order_no'],how='inner')
        df_merge_type_phone,num=self.get_data_phone_num(df_merge_type)
        return df_merge_type_phone,num

    # 退款订单方法（单独页面）
    def get_data_refund(self,df1,df2):
        df_merge=pd.merge(df1, df2, on='phone_num', how='inner')
        df_merge_refund = df_merge[(df_merge['page_name'] == 'refund_all_goods') | (df_merge['page_name'] == 'refund_one_good')]
        df_merge_type_phone, num = self.get_data_phone_num(df_merge_refund)
        return df_merge_type_phone,num


    # 获取订单数
    def get_data_order_num(self,df1,df2,df3=pd.DataFrame(),num=1):
        if num==1:
            df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
            df_order = self.get_data_re(df_merge, params='sncode', page_name='confirm_order', event_id='click_and_pay')
            df3 = pd.DataFrame(df_order['sncode'].unique())
            df3.columns = ['sncode']
            num_1 = df3.shape[0]
            return num_1
        else:
            df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
            df_order = self.get_data_re(df_merge, params='sncode', page_name='confirm_order', event_id='click_and_pay')
            df_merge_order_no_merge = pd.merge(df_order, df3, left_on='sncode', right_on='order_no', how='inner')
            df_merge_order_no_merge = df_merge_order_no_merge[df_merge_order_no_merge['payment_result'] == 'success']
            df3 = pd.DataFrame(df_merge_order_no_merge['sncode'].unique())
            df3.columns = ['sncode']
            num_2 = df3.shape[0]
            return num_2




    # 最后清洗数据的方法
    def save_data(self,dic1='',dic2='',sheet_name='',num=1):
        df1=pd.DataFrame(dic1,index=['人数']).T
        df2=pd.DataFrame(dic2,index=['订单数']).T
        df1.reset_index(inplace=True)
        df1.columns = ['路径','人数']
        df2.reset_index(inplace=True)
        df2.columns = ['路径','订单数']
        df_merge=pd.merge(df1,df2,on='路径',how='inner')
        df_merge['人数跳转率']=0
        df_merge['订单转化率']=0
        df_merge.to_excel('./data/test01.xlsx')
        for i in range(0,df1.shape[0]-1):
            df_merge.iloc[i + 1, 3] = df_merge.iloc[i + 1, 1] / df_merge.iloc[i, 1]
            df_merge.iloc[i + 1, 4] = df_merge.iloc[i + 1, 2] / df_merge.iloc[i, 2]
        df_merge.replace([np.nan,np.inf,-np.inf],1,inplace=True)
        df_merge['人数跳转率']=df_merge['人数跳转率'].map(lambda x: str(round(x * 100, 1)) + '%')
        df_merge['订单转化率']=df_merge['订单转化率'].map(lambda x: str(round(x * 100, 1)) + '%')
        return df_merge
        # # 保存到不同的字典当中，方便后序存储
        # if num==1:
        #     dic1_all[sheet_name]=df1
        # elif num==2:
        #     dic2_all[sheet_name]=df1
        # elif num==3:
        #     dic3_all[sheet_name]=df1
        # print(f'{sheet_name}清洗完成！！')


    # 保存数据
    def save_data_1(self):
        if not os.path.exists(f'./data/save_data/{date1}-{date2}'):
            os.makedirs(f'./data/save_data/{date1}-{date2}')
        with pd.ExcelWriter(f'./data/save_data/{date1}-{date2}/data.xlsx') as witer:
            for k,v in dic1_all.items():
                v.to_excel(witer, sheet_name=k)
                print(f'{k}保存完成！！！')
        with pd.ExcelWriter(f'./data/save_data/{date1}-{date2}/data_cart.xlsx') as witer:
            for k,v in dic2_all.items():
                v.to_excel(witer, sheet_name=k)
                print(f'{k}保存完成！！！')
        with pd.ExcelWriter(f'./data/save_data/{date1}-{date2}/data_activity.xlsx') as witer:
            for k,v in dic3_all.items():
                v.to_excel(witer,sheet_name=k)
                print(f'{k}保存完成！！！')



    # 活动页数据清洗方法
    def activity_clearn(self,df1,df2,df3,dic1={},page_name='',dic2={}):
        df_activity_phone, activity_num = self.get_data_xpath(df1,df2,path=f'.*?({page_name},)+activity', page_name='activity')
        dic1['活动页'] = activity_num
        dic2['活动页'] = 0
        df_activity_goods_phone, activity_goods_num = self.get_data_xpath(df1,df_activity_phone,path=f'.*?({page_name},)+(activity,)+goods_detail',page_name='goods_detail')
        dic1['商品详情'] = activity_goods_num
        dic2['商品详情'] = 0
        df_activity_goods_click_phone, activity_goods_click_num = self.get_data_click(df1, df_activity_goods_phone, click_thing='click_immediate_buy',page_name='goods_detail')
        dic1['立即购买'] = activity_goods_click_num
        dic2['立即购买'] = 0
        df_activity_goods_confirm_phone, activity_goods_confirm_num = self.get_data_confirm_order(df1, df_activity_goods_click_phone,path=f'.*?({page_name},)+(activity,)+(goods_detail,)+confirm_order')
        activity_goods_confirm_num_order=self.get_data_order_num(df1,df_activity_goods_confirm_phone,num=1)
        df_activity_goods_confirm_phone.to_csv('./data/test01.csv')
        dic1['提交支付'] = activity_goods_confirm_num
        dic2['提交支付']=activity_goods_confirm_num_order
        df_activity_goods_confirm_pay_phone, activity_goods_confirm_pay_num = self.get_data_pay_refund(df1,df_activity_goods_confirm_phone,df3, page_name='confirm_order',params='sncode', event_id='click_and_pay')
        activity_goods_confirm_pay_num_order=self.get_data_order_num(df1,df_activity_goods_confirm_pay_phone,df3=df3,num=2)
        dic1['付款完成'] = activity_goods_confirm_pay_num
        dic2['付款完成']=activity_goods_confirm_pay_num_order
        df_activity_goods_confirm_pay_refund_phone, activity_goods_confirm_pay_refund_num = self.get_data_refund(df1, df_activity_goods_confirm_pay_phone)
        dic1['退款订单'] = activity_goods_confirm_pay_refund_num
        dic2['退款订单']=0
        return dic1,dic2



# 用户路径类
# class user_path():
#     def __init__(self):
#         self.data=GetData()
#         self.data_font,self.data_payment=self.data.get_data_sql()
#
#
#     # 首页--商品详情--立即购买--提交支付--付款完成--订单退款
#     def index_refund(self):
#         dic1={}
#         df_index_phone,index_num=self.data.get_data_first(self.data_font)
#         dic1['首页']=index_num
#         df_index_goods_phone,index_goods_num=self.data.get_data_xpath(self.data_font,df_index_phone,'index,goods_detail')
#         dic1['商品详情']=index_goods_num
#         df_index_goods_buy_phone,index_goods_buy_num=self.data.get_data_click(self.data_font,df_index_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
#         dic1['立即购买']=index_goods_buy_num
#         df_index_goods_order_phone,index_goods_order_num=self.data.get_data_confirm_order(self.data_font,df_index_goods_buy_phone,path='(index,)+(goods_detail,)+confirm_order')
#         dic1['提交支付']=index_goods_order_num
#         df_index_goods_order_pay_phone,index_goods_order_pay_phone=self.data.get_data_pay_refund(self.data_font,df_index_goods_order_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['支付完成']=index_goods_order_pay_phone
#         df_index_goods_order_refund_phone,index_goods_order_refund_phone=self.data.get_data_refund(self.data_font,df_index_goods_order_pay_phone)
#         dic1['订单退款']=index_goods_order_refund_phone
#         # self.data.save_data(dic1=dic1,sheet_name='首页-退款订单')
#         return dic1
#
#     # 首页弹窗--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
#     def index_click_refund(self):
#         dict1={}
#         df_index_click_phone,index_click_num=self.data.get_data_first(self.data_font,page_name='index',event_id='click_bounce_window')
#         dict1['首页弹窗']=index_click_num
#         df_index_click_activity_phone,index_click_activity_num=self.data.get_data_xpath(self.data_font,df_index_click_phone,path='index,activity',page_name='activity')
#         dict1['活动页']=index_click_activity_num
#         df_index_click_activity_goods_phone,index_click_activity_goods_num=self.data.get_data_xpath(self.data_font,df_index_click_activity_phone,'index,(activity,)+goods_detail')
#         dict1['商品详情']=index_click_activity_goods_num
#         df_index_goods_buy_phone,index_goods_buy_num=self.data.get_data_click(self.data_font,df_index_click_activity_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
#         dict1['立即购买']=index_goods_buy_num
#         df_index_goods_confirm_order,index_goods_confirm_order_num=self.data.get_data_xpath(self.data_font,df_index_goods_buy_phone,page_name='confirm_order',path='index,(activity,)+(goods_detail,)+confirm_order')
#         dict1['提交支付']=index_goods_confirm_order_num
#         df_index_goods_confirm_pay_order,index_goods_confirm_pay_order_num=self.data.get_data_pay_refund(self.data_font,df_index_goods_confirm_order,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
#         dict1['支付完成']=index_goods_confirm_pay_order_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font,df_index_goods_confirm_pay_order)
#         dict1['订单退款'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dict1,sheet_name='首页弹窗-退款订单')
#
#     # 分类页--分类列表--分类详情--商品详情--立即购买--提交支付--付款完成--订单退款
#     def category_refund(self):
#         dic1={}
#         df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
#         dic1['分类页']=category_num
#         df_category_detail_phone,category_detail_num=self.data.get_data_xpath(self.data_font,df_category_phone,'.*?(category,)+category_detail',page_name='category_detail')
#         dic1['分类详情']=category_detail_num
#         df_category_detail_goods_phone,category_detail_goods_num=self.data.get_data_xpath(self.data_font,df_category_detail_phone,path='.*?(category_detail,)+goods_detail',page_name='goods_detail')
#         dic1['商品详情']=category_detail_goods_num
#         df_category_detail_goods_click_phone,category_detail_click_goods=self.data.get_data_click(self.data_font,df_category_detail_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
#         dic1['立即购买']=category_detail_click_goods
#         df_category_detail_goods_confirm_phone,category_detail_goods_confirm_num=self.data.get_data_xpath(self.data_font,df_category_detail_goods_click_phone,path='.*?(category_detail,)+(goods_detail,)+confirm_order',page_name='confirm_order')
#         dic1['提交支付']=category_detail_goods_confirm_num
#         df_category_detail_goods_confirm_buy_order,category_detail_goods_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_category_detail_goods_confirm_phone,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
#         dic1['付款完成']=category_detail_goods_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font,df_category_detail_goods_confirm_buy_order)
#         dic1['订单退款'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='分类页-退款订单')
#
#     # 首页--搜索--商品详情--立即购买--提交支付--付款完成--订单退款
#     def index_search_refound(self):
#         dic1={}
#         df_index_phone,index_num=self.data.get_data_first(self.data_font)
#         dic1['首页']=index_num
#         df_index_search_phone,index_search_num=self.data.get_data_xpath(self.data_font,df_index_phone,page_name='hot_search_keywords',path='(index,)+hot_search_keywords')
#         dic1['搜索']=index_search_num
#         df_index_search_goods_phone,index_search_goods_num=self.data.get_data_xpath(self.data_font,df_index_search_phone,path='(index,)+(hot_search_keywords,)+goods_detail')
#         dic1['商品详情']=index_search_goods_num
#         df_index_search_goods_click_phone,index_search_goods_click_num=self.data.get_data_click(self.data_font,df_index_search_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
#         dic1['立即购买']=index_search_goods_click_num
#         df_index_search_goods_click_confirm_phone,index_search_goods_click_confirm_num=self.data.get_data_xpath(self.data_font,df_index_search_goods_click_phone,path='(index,)+(hot_search_keywords,)+(goods_detail,)+confirm_order')
#         dic1['提交支付']=index_search_goods_click_confirm_num
#         df_index_search_goods_click_confirm_pay_phone,index_search_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_index_search_goods_click_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['付款完成']=index_search_goods_click_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font,df_index_search_goods_click_confirm_pay_phone)
#         dic1['订单退款'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='首页-搜索-退款订单')
#
#     # 品牌页--品牌列表--品牌详情--商品详情--立即购买--提交支付--付款完成--订单退款
#     def brand_refund(self):
#         dic1={}
#         df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
#         dic1['品牌页']=category_num
#         df_brand_detail_phone, brand_detail_num = self.data.get_data_xpath(self.data_font, df_category_phone,'.*?(category,)+brand_detail',page_name='brand_detail')
#         dic1['品牌详情']=brand_detail_num
#         df_brand_detail_goods_phone, brand_detail_goods_num = self.data.get_data_xpath(self.data_font,df_brand_detail_phone,path='.*?(category,)+(brand_detail,)+goods_detail')
#         dic1['商品详情']=brand_detail_goods_num
#         df_brand_detail_goods_click_phone,brand_detail_goods_click_num=self.data.get_data_click(self.data_font,df_brand_detail_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
#         dic1['立即购买']=brand_detail_goods_click_num
#         df_brand_detail_goods_confirm_phone,brand_detail_goods_click_confirm_num=self.data.get_data_xpath(self.data_font,df_brand_detail_goods_click_phone,path='.*?(category,)+(brand_detail,)+(goods_detail,)+confirm_order',page_name='confirm_order')
#         dic1['提交支付']=brand_detail_goods_click_confirm_num
#         df_brand_detail_goods_confirm_pay_phone,brand_detail_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_brand_detail_goods_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['付款完成']=brand_detail_goods_click_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font,df_brand_detail_goods_confirm_pay_phone)
#         dic1['订单退款'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='品牌页-退款订单')
#
#     # 首页--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
#     def index_activity_refund(self):
#         dic1 ={}
#         df_index_phone,index_num=self.data.get_data_first(self.data_font)
#         dic1['首页']=index_num
#         df_index_activity_phone,index_activity_num=self.data.get_data_xpath(self.data_font,df_index_phone,path='(index,)+activity',page_name='activity')
#         dic1['活动页']=index_activity_num
#         df_index_activity_goods_phone,index_activity_goods_num=self.data.get_data_xpath(self.data_font,df_index_activity_phone,path='(index,)+(activity,)+goods_detail',page_name='goods_detail')
#         dic1['商品详情页']=index_activity_goods_num
#         df_index_activity_goods_click_phone,index_activity_goods_click_num=self.data.get_data_click(self.data_font,df_index_activity_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
#         dic1['立即购买']=index_activity_goods_click_num
#         df_index_activity_goods_click_confirm_phone,index_activity_goods_click_confirm_num=self.data.get_data_xpath(self.data_font,df_index_activity_goods_click_phone,path='(index,)+(activity,)+(goods_detail,)+confirm_order')
#         dic1['提交支付']=index_activity_goods_click_confirm_num
#         df_index_activity_goods_click_confirm_pay_phone,index_activity_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_index_activity_goods_click_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['付款完成']=index_activity_goods_click_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font,df_index_activity_goods_click_confirm_pay_phone)
#         dic1['订单退款'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='首页-活动页-退款订单')
#
#     # 各个广告位--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
#     def activity_refund(self):
#         dic1={}
#         df_click_phone,click_num = self.data.get_data_click_first(self.data_font,event_id1='click_bounce_window',event_id2='click_rotation_banner',event_id3='click_layout_item')
#         dic1['广告位']=click_num
#         df_click_activity_phone,click_activity_num=self.data.get_data_xpath(self.data_font,df_click_phone,path='.*?activity',page_name='activity')
#         dic1['活动页']=click_activity_num
#         df_click_activity_goods_phone,click_activity_goods_num=self.data.get_data_xpath(self.data_font, df_click_activity_phone,path='.*?(activity,)+goods_detail')
#         dic1['商品详情页']=click_activity_goods_num
#         df_click_activity_goods_buy_phone,click_activity_goods_buy_num=self.data.get_data_click(self.data_font,df_click_activity_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
#         dic1['立即购买']=click_activity_goods_buy_num
#         df_click_activity_goods_confirm_phone,click_activity_goods_confirm_num=self.data.get_data_xpath(self.data_font,df_click_activity_goods_buy_phone,path='.*?(activity,)+(goods_detail,)+confirm_order',page_name='confirm_order')
#         dic1['提交支付']=click_activity_goods_confirm_num
#         df_click_activity_goods_order_pay_phone,click_activity_goods_order_pay_num=self.data.get_data_pay_refund(self.data_font,df_click_activity_goods_confirm_phone,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
#         dic1['付款完成']=click_activity_goods_order_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font,df_click_activity_goods_order_pay_phone)
#         dic1['订单退款'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='广告位-退款订单')
#
#     # 我的页面--订单列表--订单详情--商品详情--立即购买--提交支付--付款完成--订单退款
#     def my_page_refund(self):
#         dic1={}
#         df_my_page_phone,my_page_num=self.data.get_data_first(self.data_font,page_name='my_page')
#         dic1['我的页面']=my_page_num
#         df_my_order_phone,my_order_num=self.data.get_data_first(self.data_font,page_name='my_order')
#         dic1['订单列表']=my_order_num
#         df_my_order_detail_phone,my_order_detail_num=self.data.get_data_xpath(self.data_font,df_my_order_phone,path='(my_page,)+(my_order,)+order_detail',page_name='order_detail')
#         dic1['订单详情']=my_order_detail_num
#         df_my_order_detail_goods_phone,my_order_detail_goods_num=self.data.get_data_xpath(self.data_font,df_my_order_detail_phone,path='(my_page,)+(my_order,)+(order_detail,)+goods_detail',page_name='goods_detail')
#         dic1['商品详情']=my_order_detail_goods_num
#         df_my_order_detail_goods_click_phone,my_order_detail_goods_click_num=self.data.get_data_click(self.data_font,df_my_order_detail_goods_phone,page_name='goods_detail',click_thing='click_immediate_buy')
#         dic1['立即购买']=my_order_detail_goods_click_num
#         df_my_order_detail_goods_click_confirm_phone,my_order_detail_goods_click_confirm_num=self.data.get_data_xpath(self.data_font,df_my_order_detail_goods_click_phone,path='(my_page,)+(my_order,)+(order_detail,)+(goods_detail,)+confirm_order',page_name='confirm_order')
#         dic1['提交支付']=my_order_detail_goods_click_confirm_num
#         df_my_order_detail_goods_click_confirm_pay_phone,my_order_detail_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_my_order_detail_goods_click_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['付款完成']=my_order_detail_goods_click_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font,df_my_order_detail_goods_click_confirm_pay_phone)
#         dic1['订单退款'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='我的页面-退款订单')


# 用户路径类-购物车。
# class user_path_cart():
#     def __init__(self):
#         self.data = GetData()
#         self.data_font, self.data_payment = self.data.get_data_sql()
#
#     # 首页--商品详情--加入购物车--购物车--领券购买--提交支付--付款完成--订单退款
#     def index_refund(self):
#         dic1={}
#         df_index_phone,index_num=self.data.get_data_first(self.data_font)
#         dic1['首页']=index_num
#         df_index_goods_phone,index_goods_num=self.data.get_data_xpath(self.data_font,df_index_phone,'index,goods_detail')
#         dic1['商品详情']=index_goods_num
#         df_index_goods_add_cart_phone, index_goods_add_cart_num=self.data.get_data_click(self.data_font,df_index_goods_phone,page_name='goods_detail',click_thing='add_product_to_cart')
#         dic1['加入购物车']=index_goods_add_cart_num
#         df_index_goods_cart_phone,index_goods_cart_num=self.data.get_data_xpath(self.data_font,df_index_goods_add_cart_phone,path='(index,)+(goods_detail,)+cart',page_name='cart')
#         dic1['购物车']=index_goods_cart_num
#         df_index_goods_cart_click_phone,index_goods_cart_click_num=self.data.get_data_click(self.data_font,df_index_goods_cart_phone,click_thing='click_settlement',page_name='cart')
#         dic1['点击购买']=index_goods_cart_click_num
#         df_index_goods_order_phone,index_goods_order_num=self.data.get_data_xpath(self.data_font,df_index_goods_cart_click_phone,page_name='confirm_order',path='(index,)+(goods_detail,)+(cart,)+confirm_order')
#         dic1['提交支付']=index_goods_order_num
#         df_index_goods_order_pay_phone,index_goods_order_pay_phone=self.data.get_data_pay_refund(self.data_font,df_index_goods_order_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['付款完成']=index_goods_order_pay_phone
#         df_index_goods_order_refund_phone,index_goods_order_refund_phone=self.data.get_data_refund(self.data_font,df_index_goods_order_pay_phone)
#         dic1['退款订单']=index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='首页-加购-退款订单',num=2)
#
#
#     # 首页弹窗--活动页--商品详情--加入购物车--购物车--领券购买--提交支付--付款完成--订单退款
#     def index_click_refund(self):
#         dict1={}
#         df_index_click_phone,index_click_num=self.data.get_data_first(self.data_font,page_name='index',event_id='click_bounce_window')
#         dict1['首页弹窗']=index_click_num
#         df_index_click_activity_phone,index_click_activity_num=self.data.get_data_xpath(self.data_font,df_index_click_phone,path='index,activity',page_name='activity')
#         dict1['活动页']=index_click_activity_num
#         df_index_click_activity_goods_phone,index_click_activity_goods_num=self.data.get_data_xpath(self.data_font,df_index_click_activity_phone,'index,(activity,)+goods_detail')
#         dict1['商品详情页']=index_click_activity_goods_num
#         df_index_goods_add_cart_phone,index_goods_add_cart_num=self.data.get_data_click(self.data_font,df_index_click_activity_goods_phone,page_name='goods_detail',click_thing='add_product_to_cart')
#         dict1['加入购物车']=index_goods_add_cart_num
#         df_index_goods_cart_phone,index_goods_cart_num=self.data.get_data_xpath(self.data_font,df_index_goods_add_cart_phone,page_name='cart',path='(index,)+(activity,)+(goods_detail,)+cart')
#         dict1['购物车页']=index_goods_cart_num
#         df_index_goods_cart_click_phone,index_goods_cart_click_num=self.data.get_data_click(self.data_font,df_index_goods_cart_phone,click_thing='click_settlement',page_name='cart')
#         dict1['点击购买']=index_goods_cart_click_num
#         df_index_goods_confirm_order,index_goods_confirm_order_num=self.data.get_data_xpath(self.data_font,df_index_goods_cart_click_phone,page_name='confirm_order',path='(index,)+(activity,)+(goods_detail,)+(cart,)+confirm_order')
#         dict1['提交支付']=index_goods_confirm_order_num
#         df_index_goods_confirm_pay_order,index_goods_confirm_pay_order_num=self.data.get_data_pay_refund(self.data_font,df_index_goods_confirm_order,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
#         dict1['付款完成']=index_goods_confirm_pay_order_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font, df_index_goods_confirm_pay_order)
#         dict1['退款订单'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dict1,sheet_name='首页弹窗-加购-退款订单',num=2)
#
#     # 分类页--分类列表--分类详情--商品详情--加入购物车--购物车--领券购买--提交支付--付款完成--订单退款
#     def category_refund(self):
#         dic1={}
#         df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
#         dic1['分类页']=category_num
#         df_category_detail_phone,category_detail_num=self.data.get_data_xpath(self.data_font,df_category_phone,'.*?(category,)+category_detail',page_name='category_detail')
#         dic1['分类详情']=category_detail_num
#         df_category_detail_goods_phone,category_detail_goods_num=self.data.get_data_xpath(self.data_font,df_category_detail_phone,path='.*?(category,)+(category_detail,)+goods_detail',page_name='goods_detail')
#         dic1['商品详情']=category_detail_goods_num
#         df_category_detail_goods_add_cart_phone,category_detail_goods_add_cart=self.data.get_data_click(self.data_font,df_category_detail_goods_phone,page_name='goods_detail',click_thing='add_product_to_cart')
#         dic1['加入购物车']=category_detail_goods_add_cart
#         df_category_detail_goods_cart_phone,category_detail_goods_cart_num=self.data.get_data_xpath(self.data_font,df_category_detail_goods_add_cart_phone,path='.*?(category,)+(category_detail,)+(goods_detail,)+cart',page_name='cart')
#         dic1['购物车']=category_detail_goods_cart_num
#         df_category_detail_goods_cart_click_phone,category_detail_goods_cart_click_num=self.data.get_data_click(self.data_font,df_category_detail_goods_cart_phone,page_name='cart',click_thing='click_settlement')
#         dic1['点击购买']=category_detail_goods_cart_click_num
#         df_category_detail_goods_cart_confirm_phone,category_detail_goods_cart_confirm_num=self.data.get_data_xpath(self.data_font,df_category_detail_goods_cart_click_phone,path='.*?(category_detail,)+(goods_detail,)+(cart,)+confirm_order',page_name='confirm_order')
#         dic1['提价支付']=category_detail_goods_cart_confirm_num
#         df_category_detail_goods_cart_confirm_buy_order,category_detail_goods_cart_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_category_detail_goods_cart_confirm_phone,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
#         dic1['支付完成']=category_detail_goods_cart_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font, df_category_detail_goods_cart_confirm_buy_order)
#         dic1['退款订单'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='分类页-加购-退款订单',num=2)
#
#     # 首页--搜索--商品详情--加入购物车--购物车--领券购买--提交支付--付款完成--订单退款
#     def index_search_refound(self):
#         dic1={}
#         df_index_phone,index_num=self.data.get_data_first(self.data_font)
#         dic1['首页']=index_num
#         df_index_search_phone,index_search_num=self.data.get_data_xpath(self.data_font,df_index_phone,page_name='hot_search_keywords',path='(index,)+hot_search_keywords')
#         dic1['搜索页']=index_search_num
#         df_index_search_goods_phone,index_search_goods_num=self.data.get_data_xpath(self.data_font,df_index_search_phone,path='(index,)+(hot_search_keywords,)+goods_detail')
#         dic1['商品详情页']=index_search_goods_num
#         df_index_search_goods_add_cart_phone,index_search_goods_add_cart_num=self.data.get_data_click(self.data_font,df_index_search_goods_phone,page_name='goods_detail',click_thing='add_product_to_cart')
#         dic1['加入购物车']=index_search_goods_add_cart_num
#         df_index_search_goods_cart_phone,index_search_goods_cart_num=self.data.get_data_xpath(self.data_font,df_index_search_goods_add_cart_phone,path='(index,)+(hot_search_keywords,)+(goods_detail,)+cart',page_name='cart')
#         dic1['购物车页面']=index_search_goods_cart_num
#         df_index_search_goods_cart_click_phone,index_search_goods_cart_click_num=self.data.get_data_click(self.data_font,df_index_search_goods_cart_phone,page_name='cart',click_thing='click_settlement')
#         dic1['点击购买']=index_search_goods_cart_click_num
#         df_index_search_goods_cart_confirm_phone,index_search_goods_cart_confirm_num=self.data.get_data_xpath(self.data_font,df_index_search_goods_cart_click_phone,path='(index,)+(hot_search_keywords,)+(goods_detail,)+(cart,)+confirm_order')
#         dic1['提交支付']=index_search_goods_cart_confirm_num
#         df_index_search_goods_click_confirm_pay_phone,index_search_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_index_search_goods_cart_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['支付完成']=index_search_goods_click_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font, df_index_search_goods_click_confirm_pay_phone)
#         dic1['退款订单'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='首页-搜索-退款订单',num=2)
#
#     # 品牌页--品牌列表--品牌详情--商品详情--加入购物车--购物车--领券购买--提交支付--付款完成--订单退款
#     def brand_refund(self):
#         dic1={}
#         df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
#         dic1['品牌页']=category_num
#         df_brand_detail_phone, brand_detail_num = self.data.get_data_xpath(self.data_font, df_category_phone,'.*?(category,)+brand_detail',page_name='brand_detail')
#         dic1['品牌详情']=brand_detail_num
#         df_brand_detail_goods_phone, brand_detail_goods_num = self.data.get_data_xpath(self.data_font,df_brand_detail_phone,path='.*?(category,)+(brand_detail,)+goods_detail')
#         dic1['商品详情页']=brand_detail_goods_num
#         df_brand_detail_goods_add_cart_phone,brand_detail_goods_add_cart_num=self.data.get_data_click(self.data_font,df_brand_detail_goods_phone,page_name='goods_detail',click_thing='add_product_to_cart')
#         dic1['加入购物车']=brand_detail_goods_add_cart_num
#         df_brand_detail_goods_cart_phone,brand_detail_goods_cart_num=self.data.get_data_xpath(self.data_font,df_brand_detail_goods_add_cart_phone,path='.*?(category,)+(brand_detail,)+(goods_detail,)+cart',page_name='cart')
#         dic1['购物车页面']=brand_detail_goods_cart_num
#         df_brand_detail_goods_cart_click_phone,brand_detail_goods_cart_click_num=self.data.get_data_click(self.data_font,df_brand_detail_goods_cart_phone,page_name='cart',click_thing='click_settlement')
#         dic1['点击购买']=brand_detail_goods_cart_click_num
#         df_brand_detail_goods_cart_confirm_phone,brand_detail_goods_cart_confirm_num=self.data.get_data_xpath(self.data_font,df_brand_detail_goods_cart_click_phone,path='.*?(category,)+(brand_detail,)+(goods_detail,)+(cart,)+confirm_order',page_name='confirm_order')
#         dic1['提交支付']=brand_detail_goods_cart_confirm_num
#         df_brand_detail_goods_cart_confirm_pay_phone,brand_detail_goods_cart_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_brand_detail_goods_cart_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['付款完成']=brand_detail_goods_cart_click_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font, df_brand_detail_goods_cart_confirm_pay_phone)
#         dic1['退款订单'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='品牌页-加购-退款订单',num=2)
#
#     # 首页--活动页--商品详情--加入购物车--购物车--领券购买--提交支付--付款完成--订单退款
#     def index_activity_refund(self):
#         dic1 ={}
#         df_index_phone,index_num=self.data.get_data_first(self.data_font)
#         dic1['首页']=index_num
#         df_index_activity_phone,index_activity_num=self.data.get_data_xpath(self.data_font,df_index_phone,path='(index,)+activity',page_name='activity')
#         dic1['活动页']=index_activity_num
#         df_index_activity_goods_phone,index_activity_goods_num=self.data.get_data_xpath(self.data_font,df_index_activity_phone,path='(index,)+(activity,)+goods_detail',page_name='goods_detail')
#         dic1['商品详情页']=index_activity_goods_num
#         df_index_activity_goods_add_cart_phone,index_activity_goods_add_cart_num=self.data.get_data_click(self.data_font,df_index_activity_goods_phone,page_name='goods_detail',click_thing='add_product_to_cart')
#         dic1['加入购物车']=index_activity_goods_add_cart_num
#         df_index_activity_goods_cart_phone,index_activity_goods_cart_num=self.data.get_data_xpath(self.data_font,df_index_activity_goods_add_cart_phone,path='(index,)+(activity,)+(goods_detail,)+cart',page_name='cart')
#         dic1['购物车']=index_activity_goods_cart_num
#         df_index_activity_goods_cart_click_phone,index_activity_goods_cart_click_num=self.data.get_data_click(self.data_font,df_index_activity_goods_cart_phone,page_name='cart',click_thing='click_settlement')
#         dic1['点击购买']=index_activity_goods_cart_click_num
#         df_index_activity_goods_cart_confirm_phone,index_activity_goods_cart_confirm_num=self.data.get_data_xpath(self.data_font,df_index_activity_goods_cart_click_phone,path='(index,)+(activity,)+(goods_detail,)+(cart,)+confirm_order')
#         dic1['提交支付']=index_activity_goods_cart_confirm_num
#         df_index_activity_goods_click_confirm_pay_phone,index_activity_goods_click_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_index_activity_goods_cart_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['支付完成']=index_activity_goods_click_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font, df_index_activity_goods_click_confirm_pay_phone)
#         dic1['退款订单'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='首页-活动页-加购-退款订单',num=2)
#
#     # 各个广告位--活动页--商品详情--加入购物车--购物车--领券购买--提交支付--付款完成--订单退款
#     def activity_refund(self):
#         dic1={}
#         df_click_phone,click_num = self.data.get_data_click_first(self.data_font,event_id1='click_bounce_window',event_id2='click_rotation_banner',event_id3='click_layout_item')
#         dic1['广告位点击']=click_num
#         df_click_activity_phone,click_activity_num=self.data.get_data_xpath(self.data_font,df_click_phone,path='.*?activity',page_name='activity')
#         dic1['活动页']=click_activity_num
#         df_click_activity_goods_phone,click_activity_goods_num=self.data.get_data_xpath(self.data_font, df_click_activity_phone,path='.*?(activity,)+goods_detail')
#         dic1['商品闲情页']=click_activity_goods_num
#         df_click_activity_goods_add_cart_phone,click_activity_goods_add_cart_num=self.data.get_data_click(self.data_font,df_click_activity_goods_phone,page_name='goods_detail',click_thing='add_product_to_cart')
#         dic1['加入购物车']=click_activity_goods_add_cart_num
#         df_click_activity_goods_cart_phone,click_activity_goods_cart_num=self.data.get_data_xpath(self.data_font,df_click_activity_goods_add_cart_phone,path='.*?(activity,)+(goods_detail,)+cart')
#         dic1['购物车页面']=click_activity_goods_cart_num
#         df_click_activity_goods_cart_click_phone,click_activity_goods_cart_click_num=self.data.get_data_click(self.data_font,df_click_activity_goods_cart_phone,page_name='cart',click_thing='click_settlement')
#         dic1['点击购买']=click_activity_goods_cart_click_num
#         df_click_activity_goods_cart_confirm_phone,click_activity_goods_cart_confirm_num=self.data.get_data_xpath(self.data_font,df_click_activity_goods_cart_click_phone,path='.*?(activity,)+(goods_detail,)+(cart,)+confirm_order',page_name='confirm_order')
#         dic1['提交支付']=click_activity_goods_cart_confirm_num
#         df_click_activity_goods_order_pay_phone,click_activity_goods_order_pay_num=self.data.get_data_pay_refund(self.data_font,df_click_activity_goods_cart_confirm_phone,self.data_payment,page_name='confirm_order',event_id='click_and_pay',params='sncode')
#         dic1['支付完成']=click_activity_goods_order_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font, df_click_activity_goods_order_pay_phone)
#         dic1['退款订单'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='广告位-加购-退款订单',num=2)
#
#     # 我的页面--订单列表--订单详情--商品详情--加入购物车--购物车--领券购买--提交支付--付款完成--订单退款
#     def my_page_refund(self):
#         dic1={}
#         df_my_page_phone,my_page_num=self.data.get_data_first(self.data_font,page_name='my_page')
#         dic1['我的页面']=my_page_num
#         df_my_order_phone,my_order_num=self.data.get_data_first(self.data_font,page_name='my_order')
#         dic1['我的订单']=my_order_num
#         df_my_order_detail_phone,my_order_detail_num=self.data.get_data_xpath(self.data_font,df_my_order_phone,path='(my_page,)+(my_order,)+order_detail',page_name='order_detail')
#         dic1['订单详情']=my_order_detail_num
#         df_my_order_detail_goods_phone,my_order_detail_goods_num=self.data.get_data_xpath(self.data_font,df_my_order_detail_phone,path='(my_page,)+(my_order,)+(order_detail,)+goods_detail',page_name='goods_detail')
#         dic1['商品详情']=my_order_detail_goods_num
#         df_my_order_detail_goods_add_cart_phone,my_order_detail_goods_add_cart_num=self.data.get_data_click(self.data_font,df_my_order_detail_goods_phone,page_name='goods_detail',click_thing='add_product_to_cart')
#         dic1['添加购物车']=my_order_detail_goods_add_cart_num
#         df_my_order_detail_goods_cart_phone,my_order_detail_goods_cart_num=self.data.get_data_xpath(self.data_font,df_my_order_detail_goods_add_cart_phone,path='(my_page,)+(my_order,)+(order_detail,)+(goods_detail,)+cart',page_name='cart')
#         dic1['购物车页面']=my_order_detail_goods_cart_num
#         df_my_order_detail_goods_cart_click_phone,my_order_detail_goods_cart_click_num=self.data.get_data_click(self.data_font,df_my_order_detail_goods_cart_phone,page_name='cart',click_thing='click_settlement')
#         dic1['点击购买']=my_order_detail_goods_cart_click_num
#         df_my_order_detail_goods_cart_confirm_phone,my_order_detail_goods_cart_confirm_num=self.data.get_data_xpath(self.data_font,df_my_order_detail_goods_cart_click_phone,path='(my_page,)+(my_order,)+(order_detail,)+(goods_detail,)+(cart,)+confirm_order',page_name='confirm_order')
#         dic1['提交支付']=my_order_detail_goods_cart_confirm_num
#         df_my_order_detail_goods_cart_confirm_pay_phone,my_order_detail_goods_cart_confirm_pay_num=self.data.get_data_pay_refund(self.data_font,df_my_order_detail_goods_cart_confirm_phone,self.data_payment,page_name='confirm_order',params='sncode',event_id='click_and_pay')
#         dic1['支付完成']=my_order_detail_goods_cart_confirm_pay_num
#         df_index_goods_order_refund_phone, index_goods_order_refund_phone = self.data.get_data_refund(self.data_font, df_my_order_detail_goods_cart_confirm_pay_phone)
#         dic1['退款订单'] = index_goods_order_refund_phone
#         self.data.save_data(dic1=dic1,sheet_name='我的页面-退款订单',num=2)


# 各个广告位类
class activity_path():
    def __init__(self):
        self.data = GetData()
        self.data_font, self.data_payment = self.data.get_data_sql()

    # 分类页面--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def category_activity_refund(self):
        dic1={}
        dic2={}
        df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
        dic1['分类页']=category_num
        dic2['分类页']=0
        dic3,dic4=self.data.activity_clearn(self.data_font,df_category_phone,self.data_payment,dic1=dic1,page_name='category',dic2=dic2)
        return dic3,dic4

    # 我的页面--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def my_page_activity_refund(self):
        dic1={}
        df_my_page_phone, my_page_num = self.data.get_data_first(self.data_font, page_name='my_page')
        dic1['我的页面'] = my_page_num
        dic2=self.data.activity_clearn(self.data_font,df_my_page_phone,self.data_payment,dic1=dic1,page_name='my_page')
        return dic2

    # 支付结果页--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def pay_result_activity_refund(self):
        dic1={}
        df_pay_result_phone,pay_result_num=self.data.get_data_first(self.data_font, page_name='pay_result_list')
        dic1['支付结果页']=pay_result_num
        dic2=self.data.activity_clearn(self.data_font,df_pay_result_phone,self.data_payment,dic1=dic1,page_name='pay_result_list')
        return dic2
        pass

    # 品牌详情页--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def brand_detail_activity_refund(self):
        dic1={}
        df_brand_detail_phone,brand_detail_num=self.data.get_data_first(self.data_font,page_name='brand_detail')
        dic1['品牌详情']=brand_detail_num
        dic2=self.data.activity_clearn(self.data_font,df_brand_detail_phone,self.data_payment,dic1=dic1,page_name='brand_detail')
        return dic2

    # 首页--点击轮播图--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_roatation_activity_refund(self):
        dic1={}
        dic2={}
        df_index_phone,index_num=self.data.get_data_first(self.data_font,page_name='index')
        dic1['首页']=index_num
        dic2['首页']=0
        df_click_rotation_banner_phone,click_rotation_banner_num=self.data.get_data_first(self.data_font,page_name='index',event_id='click_rotation_banner')
        dic1['首页轮播图']=click_rotation_banner_num
        dic2['首页轮播图']=0
        print('开始清洗公共部分')
        dic3,dic4=self.data.activity_clearn(self.data_font,df_click_rotation_banner_phone,self.data_payment,dic1=dic1,page_name='index',dic2=dic2)
        print('公共部分清洗完成')
        df_zong=self.data.save_data(dic1=dic3,dic2=dic4,sheet_name='首页轮播图')
        return df_zong





# 执行方法
# user=user_path()
# user_cart=user_path_cart()


# def user_path_1():
#     user.index_refund()
#     user.index_click_refund()
#     user.category_refund()
#     user.index_search_refound()
#     user.brand_refund()
#     user.index_activity_refund()
#     user.activity_refund()
#     user.my_page_refund()

#
# def user_path_2():
#     user_cart.index_refund()
#     user_cart.index_click_refund()
#     user_cart.category_refund()
#     user_cart.index_search_refound()
#     user_cart.brand_refund()
#     user_cart.index_activity_refund()
#     user_cart.activity_refund()
#     user_cart.my_page_refund()


if __name__ == '__main__':
    # # 程序开始执行的时间
    time_start=time.time()
    # data_1=GetData()
    # list0=[]
    # # 创建4线程同时统计加购和不加购两条路径
    # t1=threading.Thread(target=user_path_1)
    # t2=threading.Thread(target=user_path_2)
    # t1.start()
    # t2.start()
    # t1.join()
    # t2.join()
    # # 调用保存方法
    # data_1.save_data_1()
    # # 程序结束执行的时间
    # time_end = time.time()
    # # 计算程序执行所需时间
    # print("程序运行时间：%.2f s" % (time_end-time_start))
    activity=activity_path()
    # print(activity.category_activity_refund())
    # print(activity.my_page_activity_refund())
    # print(activity.brand_detail_activity_refund())
    print(activity.index_roatation_activity_refund())
    # print(activity.pay_result_activity_refund())
    # print(user.index_refund())
    time_end = time.time()
    print("程序运行时间：%.2f s" % (time_end-time_start))