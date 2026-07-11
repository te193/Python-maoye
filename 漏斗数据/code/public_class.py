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
        """
        :param date1 开始日期
        :param date2 结束日期
        :param x 埋点数据库中的表
        """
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
        return data_font,data_order_payment

    def get_data_ad_click(self):
        sql1='''
        select
        ma.advertising_code ,
        ma.title ,
        ma.advertising_position_code ,
        map2.title 
        from mz_advertising ma left join mz_advertising_position map2 on ma.advertising_position_code =map2.advertising_position_code 
        '''
        df1=qf.data_fetcher_xiaochengxu(sql1)
        return df1

    # 获取电话号码
    # 按照天进行统计汇总
    def get_data_phone_num(self,df1):
        df2=df1.groupby('day').agg({'phone_num':pd.Series.nunique})
        num=df2['phone_num'].sum()
        df3=df1.groupby(['phone_num','day'])[['page_name']].count()
        df3=df3.reset_index().drop('page_name',axis=1)
        return df3,num

    # 获取商详页xpath
    def get_goods_xpath(self,list1,page_name):
        for i in list1:
            if re.search(f'.*?,{page_name}',i):
                return i

    # 正则匹配数据
    def get_data_re(self,df1,params='xpath',page_name='',event_id=''):
        """
        :param df1 :数据表
        :param params:正则匹配的字段
        :param page_name:数据参数所在页面名
        :param event_id:埋点事件id
        """
        if page_name!='' and event_id!='':
            df1 = df1[(df1['page_name'] == page_name) & (df1['event_id'] == event_id)]
        elif page_name!='' and event_id == '':
            df1 = df1[(df1['page_name'] == page_name)]
        elif event_id!='' and page_name == '':
            df1=df1[(df1['event_id'] == event_id)]
        if df1.shape[0] !=0:
            if params=='spu_no':
                df2 = df1.copy()
                df2[params] = df1['params'].map(lambda x: re.findall('.*?"id":"(.*?)","is_seckill".*?', x))
                df2 = df2[df2[params].map(lambda x: len(x) > 0)]
                df2[params] = df2[params].map(lambda x: x[0])
                df1[params] = df1['params'].map(lambda x: re.findall('.*?spu_no":"(.*?)".*?', x))
                df1 = df1[df1[params].map(lambda x: len(x) > 0)]
                df1[params] = df1[params].map(lambda x: x[0])
                return df2.append(df1, ignore_index=True)
            elif page_name=='goods_detail' and params=='xpath':
                df1[params] = df1['params'].map(lambda x: re.findall(f'.*?"{params}":"(.*?)".*?', x))
                df2 = df1[df1[params].map(lambda x: len(x) > 0)]
                df2[params] = df2[params].map(lambda x: self.get_goods_xpath(x,page_name) if len(x)>1 else x[0])
                self.remove_memory(df1)
                return df2
            else:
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
        """
        :param df1:数据表
        :param params:跳转路径
        """
        df1['temp']=df1['xpath'].map(lambda x:re.search(params,str(x)))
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
    def get_data_xpath(self,df1,df2,path='',page_name='goods_detail'):
        """
        :param df1: 原始数据表
        :param df2: 用户电话表
        :param path: 跳转路径
        :param page_name: 跳转的页面名称
        """
        if df2.shape[0]!=0:
            df_merge=pd.merge(df1,df2,on=['phone_num','day'],how='inner')
            self.remove_memory(df1)
            df_merge=df_merge[df_merge['page_name']==page_name]
            # 调用正则方法
            df_merge_xpath=self.get_data_re(df_merge,params='xpath',page_name=page_name)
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


    # 页面点击方法spu_no
    def get_data_click1(self,df1,df2,page_name1='goods_detail',page_name2='',click_thing1='viewAppear',click_thing2='',path=''):
        df_merge = pd.merge(df1, df2, on=['phone_num','day'], how='inner')
        self.remove_memory(df1)
        df_merge1=self.get_data_re(df_merge,params='xpath',page_name=page_name1,event_id=click_thing1)
        df_merge1=self.get_data_re_xpath(df_merge1,params=path)
        df_merge_spu_no1=self.get_data_re(df_merge1,params='spu_no',page_name=page_name1,event_id=click_thing1)
        df_merge_spu_no1.drop('page_name',axis=1,inplace=True)
        df_merge_spu_no2=self.get_data_re(df_merge,params='spu_no',page_name=page_name2,event_id=click_thing2)
        df_merge_spu_no=pd.merge(df_merge_spu_no1,df_merge_spu_no2,on=['phone_num','day','spu_no'],how='inner')
        # df_merge_spu_no.to_csv('./data_test01.csv')
        df_merge_click_phone,num=self.get_data_phone_num(df_merge_spu_no)
        return df_merge_click_phone,num



    # 提交订单方法
    def get_data_confirm_order(self,df1,df2,path=''):
        df_path=self.get_data_xpath(df1,df2,path=path,page_name='confirm_order')[0]
        df_merge = pd.merge(df1, df_path, on=['phone_num','day'], how='inner')
        self.remove_memory(df1)
        df_merge_type=self.get_data_re(df_merge,params='sncode',page_name='confirm_order',event_id='click_and_pay')
        df_merge_type_phone,num = self.get_data_phone_num(df_merge_type)
        return df_merge_type_phone,num



    # 提交订单方法 spu_no
    def get_data_confirm_order1(self,df1,df2,type='goods',page_name='',event_id=''):
        df_merge = pd.merge(df1,df2, on=['phone_num','day'], how='inner')
        self.remove_memory(df1)
        df_merge_type1=self.get_data_re(df_merge,params='spu_no',page_name='confirm_order',event_id='viewAppear')
        df_merge_type2=self.get_data_re(df_merge,params='spu_no',page_name=page_name,event_id=event_id)
        df_merge_type=pd.merge(df_merge_type1,df_merge_type2,on=['phone_num','day','spu_no'],how='inner')
        df_merge_type = self.get_data_re(df_merge_type, params='type')
        df_merge_type = df_merge_type[df_merge_type['type'] == type]
        df_merge_type_phone,num = self.get_data_phone_num(df_merge_type)
        return df_merge_type_phone,num


    # 支付成功方法
    def get_data_pay_refund(self,df1,df2,df3,page_name='',params='',event_id=''):
        """
        :param df1: 原始数据
        :param df2: 上一步用户跳转手机
        :param df3: 付款成功订单编号
        :param page_name: 提交支付页面
        :param params: sncode获取支付的订单编号
        :param event_id: 提交支付的订单id
        :return:
        """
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
        """
        :param df1:
        :param df2:
        :param page_name:
        :param event_id:
        :param num: 1:返回用户手机号和去重用户数；其他，返回订单号
        :return:
        """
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


    # 获取订单数
    def get_data_order_num(self,df1,df2,df3=pd.DataFrame(),num=1):
        """
        :param df1:
        :param df2:
        :param df3:
        :param num: 1，返回提交支付的订单数；其他，返回付款成功的订单数
        :return:
        """
        if num==1:
            # 获取提交支付的订单数
            df_merge = pd.merge(df1, df2, on=['phone_num','day'], how='inner')
            self.remove_memory(df1)
            df_order = self.get_data_re(df_merge, params='sncode', page_name='confirm_order', event_id='click_and_pay')
            df3 = df_order.groupby('day').agg({'sncode': pd.Series.nunique})
            num = df3['sncode'].sum()
            return num
        else:
            # 获取付款成功的订单数
            df_merge = pd.merge(df1, df2, on=['phone_num','day'], how='inner')
            self.remove_memory(df1)
            df_order = self.get_data_re(df_merge, params='sncode', page_name='confirm_order', event_id='click_and_pay')
            # df3.drop('day',inplace=True)
            df_merge_order_no_merge = pd.merge(df_order, df3, left_on='sncode', right_on='order_no', how='inner')
            df_merge_order_no_merge = df_merge_order_no_merge[df_merge_order_no_merge['payment_result'] == 'success']
            df4 = df_merge_order_no_merge.groupby('day').agg({'sncode': pd.Series.nunique})
            num = df4['sncode'].sum()
            return num





    #  计算转化率
    def save_data(self,dic1='',dic2='',sheet_name=''):
        """
        :param dic1: 人数字典
        :param dic2:  订单数字典
        :param sheet_name: 表格名称
        :return:
        """
        df1=pd.DataFrame(dic1,index=['人数']).T
        df2=pd.DataFrame(dic2,index=['订单数']).T
        df1.reset_index(inplace=True)
        df1.columns = ['路径','人数']
        df2.reset_index(inplace=True)
        df2.columns = ['路径','订单数']
        df_merge=pd.merge(df1,df2,on='路径',how='inner')
        df_merge['人数跳转率']=0
        df_merge['订单转化率']=0
        for i in range(0,df1.shape[0]-1):
            df_merge.iloc[i + 1, 3] = df_merge.iloc[i + 1, 1] / df_merge.iloc[i, 1]
            df_merge.iloc[i + 1, 4] = df_merge.iloc[i + 1, 2] / df_merge.iloc[i, 2]
        df_merge.replace([np.nan,np.inf,-np.inf],1,inplace=True)
        df_merge['人数跳转率']=df_merge['人数跳转率'].map(lambda x: str(round(x * 100, 1)) + '%')
        df_merge['订单转化率']=df_merge['订单转化率'].map(lambda x: str(round(x * 100, 1)) + '%')
        print(df_merge)
        print(sheet_name+'处理完成')
        return df_merge




    # 合并两个pandas数据，中间添加一行空格。
    def save_data2(self,df1,df2=pd.DataFrame(),sheet_name=''):
        df3=pd.DataFrame([[' ' for i in range(df1.shape[1])]],columns=df1.columns)
        df4=pd.DataFrame([df1.columns],columns=df1.columns)
        df5=df1.append([df3,df4,df2])
        df5.set_index(keys='路径',inplace=True)
        return df5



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
        dic1['提交支付'] = activity_goods_confirm_num
        dic2['提交支付']=activity_goods_confirm_num_order
        df_activity_goods_confirm_pay_phone, activity_goods_confirm_pay_num = self.get_data_pay_refund(df1,df_activity_goods_confirm_phone,df3, page_name='confirm_order',params='sncode', event_id='click_and_pay')
        activity_goods_confirm_pay_num_order=self.get_data_order_num(df1,df_activity_goods_confirm_pay_phone,df3=df3,num=2)
        dic1['付款完成'] = activity_goods_confirm_pay_num
        dic2['付款完成']=activity_goods_confirm_pay_num_order
        df_activity_goods_confirm_pay_refund_phone, activity_goods_confirm_pay_refund_num = self.get_data_refund_1(df1, df_activity_goods_confirm_pay_phone,num=1)
        dic1['退款订单'] = activity_goods_confirm_pay_refund_num
        dic2['退款订单']=self.get_data_refund_1(df1, df_activity_goods_confirm_pay_phone, num=2)
        return dic1,dic2

    def activity_cart_clearn(self,df1,df2,df3,dic1={},page_name='',dic2={}):
        df_activity_phone, activity_num = self.get_data_xpath(df1, df2, path=f'.*?({page_name},)+activity',page_name='activity')
        dic1['活动页'] = activity_num
        dic2['活动页'] = 0
        df_activity_goods_phone, activity_goods_num = self.get_data_xpath(df1, df_activity_phone,path=f'.*?({page_name},)+(activity,)+goods_detail',page_name='goods_detail')
        dic1['商品详情'] = activity_goods_num
        dic2['商品详情'] = 0
        df_activity_goods_click_phone, activity_goods_click_num = self.get_data_click(df1, df_activity_goods_phone,click_thing='add_product_to_cart',page_name='goods_detail')
        dic1['添加购物车'] = activity_goods_click_num
        dic2['添加购物车'] = 0
        df_activity_goods_cart_phone, activity_goods_cart_num = self.get_data_xpath(df1,df_activity_goods_click_phone,path=f'({page_name},)+(activity,)+(goods_detail,)+cart',page_name='cart')
        dic1['购物车页面'] = activity_goods_cart_num
        dic2['购物车页面'] = 0
        df_activity_goods_cart_click_phone, activity_goods_cart_click_num = self.get_data_click(df1, df_activity_goods_cart_phone, page_name='cart', click_thing='click_settlement')
        dic1['点击购买'] = activity_goods_cart_click_num
        dic2['点击购买'] = 0
        df_activity_goods_confirm_phone, activity_goods_confirm_num = self.get_data_confirm_order(df1,df_activity_goods_cart_click_phone,path=f'.*?({page_name},)+(activity,)+(goods_detail,)+(cart,)+confirm_order')
        activity_goods_confirm_num_order = self.get_data_order_num(df1, df_activity_goods_confirm_phone, num=1)
        dic1['提交支付'] = activity_goods_confirm_num
        dic2['提交支付'] = activity_goods_confirm_num_order
        df_activity_goods_confirm_pay_phone, activity_goods_confirm_pay_num = self.get_data_pay_refund(df1,df_activity_goods_confirm_phone,df3,page_name='confirm_order',params='sncode',event_id='click_and_pay')
        activity_goods_confirm_pay_num_order = self.get_data_order_num(df1, df_activity_goods_confirm_pay_phone,df3=df3, num=2)
        dic1['付款完成'] = activity_goods_confirm_pay_num
        dic2['付款完成'] = activity_goods_confirm_pay_num_order
        df_activity_goods_confirm_pay_refund_phone, activity_goods_confirm_pay_refund_num = self.get_data_refund_1(df1,df_activity_goods_confirm_pay_phone,num=1)
        dic1['退款订单'] = activity_goods_confirm_pay_refund_num
        dic2['退款订单'] = self.get_data_refund_1(df1, df_activity_goods_confirm_pay_phone, num=2)
        return dic1, dic2


    # 获取各广告位点击
    def ad_click(self,df1,df2,advertising='',num_=1):
        """
        :param df1: 全部数据
        :param df2: 广告编号数据
        :param advertising: 广告位编号
        :param num_: 1，返回去重人数和用户电话号码，其他返回点击次数
        :return:
        """
        df3=df1[df1['event_id']=='ad_click']
        df_ad_code=self.get_data_re(df3,params='advertising_code')
        df4=df2[df2['advertising_position_code']==advertising][['advertising_code']]
        df_ad_code_advertising=df_ad_code[df_ad_code['advertising_code'].map(lambda x : x in df4['advertising_code'].values.tolist())]
        df_ad_code_phone_num,num=self.get_data_phone_num(df_ad_code_advertising)
        if num_==1:
            return df_ad_code_phone_num,num
        else:
            return df_ad_code_advertising.shape[0]


    def remove_memory(self,object_1):
        del object_1
        gc.collect()




