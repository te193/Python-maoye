import pandas as pd
import warnings
import os
import re
from Sql.qfsql import qfsql
warnings.filterwarnings('ignore')
qf=qfsql()

class GetData():
    def get_data_sql(self):
        sql_front = '''
        select phone_num,page_name,event_type,event_id,params,from_unixtime(`timestamp`) as 'front_time' from mz_event_front_report_202110 where date(from_unixtime(`timestamp`))  between '2021-10-11' and '2021-10-11' and phone_num!=0;
        '''
        sql_order = '''
        select order_no,member_mobile,paid_time,created_at from mz_order where date(paid_time) between '2021-10-11' and '2021-10-11';
        '''
        sql_order_refund = '''
        select distinct(order_no) as 'order_no' from mz_order_product_refund where date(created_at) >'2021-10-11';
        '''

        if os.path.exists('./data/data_font.csv'):
            data_font = pd.read_csv('./data/data_font.csv', encoding='utf8', engine='python')
            data_font['phone_num'] = data_font['phone_num'].apply(str)
            data_font.fillna('a', inplace=True)
        else:
            data_font = qf.data_fetcher_maidian(sql_front)

            data_font.to_csv('./data/data_font.csv', encoding='utf8')
        data_order = qf.data_fetcher_xiaochengxu(sql_order)
        data_order_refund = qf.data_fetcher_xiaochengxu(sql_order_refund)
        return data_font,data_order,data_order_refund

    # data_font['xpath']=data_font['params'].map(lambda x:re.findall('.*?"xpath":"(.*?)".*?',x))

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
        df1[params] = df1['params'].map(lambda x: re.findall(f'.*?"{params}":"(.*?)".*?', x))
        df2 = df1[df1[params].map(lambda x: len(x) > 0)]
        df2[params] = df2[params].map(lambda x: x[0])
        return df2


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
    def get_data_click_first(self,df1,event_id1='',event_id2=''):
        df1=df1[(df1['event_id']==event_id1)|(df1['event_id']==event_id2)]
        df_click_first,num=self.get_data_phone_num(df1)
        return df_click_first,num


    # 页面跳转方法
    def get_data_xpath(self,df1,df2,path='',page_name='goods_detail'):
        df_merge=pd.merge(df1,df2,on='phone_num',how='inner')
        df_merge=df_merge[df_merge['page_name']==page_name]
        # 调用正则方法
        df_merge_xpath=self.get_data_re(df_merge,params='xpath')
        df_merge_xpath=self.get_data_re_xpath(df_merge_xpath,params=path)
        df_merge_xpath,num=self.get_data_phone_num(df_merge_xpath)
        return df_merge_xpath,num


    # 页面点击方法
    def get_data_click(self,df1,df2,click_thing,page_name='goods_detail'):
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
    def get_data_confirm_order(self,df1,df2,type='goods'):
        df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
        df_merge_type=self.get_data_re(df_merge,params='type')
        df_merge_type = df_merge_type[df_merge_type['type'] == type]
        df_merge_type_phone,num = self.get_data_phone_num(df_merge_type)
        return df_merge_type_phone,num

    # 提交订单方法 spu_no
    def get_data_confirm_order1(self,df1,df2,type='goods',page_name='',event_id=''):
        df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
        df_merge_type1=self.get_data_re(df_merge,params='spu_no',page_name='confirm_order',event_id='viewAppear')
        df_merge_type2=self.get_data_re(df_merge,params='spu_no',page_name=page_name,event_id=event_id)
        df_merge_type=pd.merge(df_merge_type1,df_merge_type2,on=['phone_num','spu_no'],how='inner')
        df_merge_type = self.get_data_re(df_merge_type, params='type')
        df_merge_type = df_merge_type[df_merge_type['type'] == type]
        df_merge_type_phone,num = self.get_data_phone_num(df_merge_type)
        return df_merge_type_phone,num


    # 支付完成和退款订单方法
    def get_data_pay_refund(self,df1,df2,df3):
        df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
        df_merge_order_no=self.get_data_re(df_merge,params='order_no')
        df_merge_order_no_merge = pd.merge(df_merge_order_no,df3,on='order_no', how='inner')
        df_merge_order_no_pay,num = self.get_data_phone_num(df_merge_order_no_merge)
        return df_merge_order_no_pay,num

    # 退款订单方法
    def get_data_refund_1(self,df1,df2,page_name='',event_id=''):
        df_merge = pd.merge(df1, df2, on='phone_num', how='inner')
        df_merge_refund=df_merge[(df_merge['page_name']=='refund_all_goods')|(df_merge['page_name']=='refund_one_goods')]
        df_merge_type1=self.get_data_re(df_merge_refund,params='order_no')
        df_merge_type2 = self.get_data_re(df_merge, params='order_no', page_name=page_name, event_id=event_id)
        df_merge_type=pd.merge(df_merge_type1,df_merge_type2,on=['order_no'],how='inner')
        df_merge_type_phone,num=self.get_data_phone_num(df_merge_type)
        return df_merge_type_phone,num

# 用户路径类
class user_path():
    def __init__(self):
        self.data=GetData()
        self.data_font,self.data_order,self.data_order_refund=self.data.get_data_sql()


    # 首页--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_refund(self):
        dic1={}
        df_index_phone,index_num=self.data.get_data_first(self.data_font)
        dic1['index']=index_num
        df_index_goods_phone,index_goods_num=self.data.get_data_xpath(self.data_font,df_index_phone,'index,goods_detail')
        dic1['goods_detail']=index_goods_num
        df_index_goods_buy_phone,index_goods_buy_num=self.data.get_data_click(self.data_font,df_index_goods_phone,'click_immediate_buy')
        dic1['immediate_buy']=index_goods_buy_num
        df_index_goods_order_phone,index_goods_order_num=self.data.get_data_confirm_order(self.data_font,df_index_goods_buy_phone)
        dic1['confirm_order']=index_goods_order_num
        df_index_goods_order_pay_phone,index_goods_order_pay_phone=self.data.get_data_pay_refund(self.data_font,df_index_goods_order_phone,self.data_order)
        dic1['pay_order']=index_goods_order_pay_phone
        df_index_goods_order_refund_phone,index_goods_order_refund_phone=self.data.get_data_pay_refund(self.data_font,df_index_goods_order_pay_phone,self.data_order_refund)
        dic1['refund_order']=index_goods_order_refund_phone
        return dic1

    # 首页弹窗--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_click_refund(self):
        dict1={}
        df_index_click_phone,index_click_num=self.data.get_data_first(self.data_font,page_name='index',event_id='click_bounce_window')
        dict1['index_window']=index_click_num
        df_index_click_activity_phone,index_click_activity_num=self.data.get_data_xpath(self.data_font,df_index_click_phone,'index,activity',page_name='activity')
        dict1['index_activity']=index_click_activity_num
        df_index_click_activity_goods_phone,index_click_activity_goods_num=self.data.get_data_xpath(self.data_font,df_index_click_activity_phone,'index,(activity,)+goods_detail')
        dict1['index_activity_goods']=index_click_activity_goods_num
        return dict1

    # 分类页--分类列表--分类详情--商品详情--立即购买--提交支付--付款完成--订单退款
    def category_refund(self):
        dic1={}
        df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
        dic1['category']=category_num
        df_category_detail_phone,category_detail_num=self.data.get_data_xpath(self.data_font,df_category_phone,'category,category_detail',page_name='category_detail')
        dic1['category_detail']=category_detail_num
        df_category_detail_goods_phone,category_detail_goods_num=self.data.get_data_xpath(self.data_font,df_category_detail_phone,path='category,(category_detail,)+goods_detail',page_name='category_detail')
        dic1['category_detail_num']=category_detail_goods_num
        return dic1

    # 首页--搜索--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_search_refound(self):
        dic1={}
        df_index_phone,index_num=self.data.get_data_first(self.data_font)
        dic1['index_num']=index_num
        df_index_search_phone,index_search_num=self.data.get_data_first(self.data_font,event_id='click_search_content')
        dic1['index_search_num']=index_search_num
        df_index_search_goods_phone,index_search_goods_num=self.data.get_data_xpath(self.data_font,df_index_search_phone,'index,(hot_search_keywords,)+goods_detail')
        dic1['index_search_goods_num']=index_search_goods_num
        return dic1

    # 品牌页--品牌列表--品牌详情--商品详情--立即购买--提交支付--付款完成--订单退款
    def brand_refund(self):
        dic1={}
        df_category_phone,category_num=self.data.get_data_first(self.data_font,page_name='category')
        dic1['category_num']=category_num
        df_brand_detail_phone, brand_detail_num = self.data.get_data_xpath(self.data_font, df_category_phone,'category,brand_detail',page_name='brand_detail')
        dic1['brand_detail_num']=brand_detail_num
        df_brand_detail_goods_phone, brand_detail_goods_num = self.data.get_data_xpath(self.data_font,df_brand_detail_phone,path='category,(brand_detail,)+goods_detail')
        dic1['brand_detail_goods_num']=brand_detail_goods_num
        return dic1

    # 首页--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def index_activity_refund(self):
        dic1 ={}
        df_index_phone,index_num=self.data.get_data_first(self.data_font)
        dic1['index_num']=index_num
        df_index_activity_phone,index_activity_num=self.data.get_data_xpath(self.data_font,df_index_phone,path='index,activity',page_name='activity')
        dic1['index_activity_num']=index_activity_num
        df_index_activity_goods_phone,index_activity_goods_num=self.data.get_data_xpath(self.data_font,df_index_activity_phone,path='index,(activity,)+goods_detail',page_name='goods_detail')
        dic1['index_search_goods_num']=index_activity_goods_num
        return dic1

    # 各个广告位--活动页--商品详情--立即购买--提交支付--付款完成--订单退款
    def activity_refund(self):
        dic1={}
        df_click_phone,click_num = self.data.get_data_click_first(self.data_font,event_id1='click_bounce_window',event_id2='click_rotation_banner')
        dic1['click_num']=click_num
        df_click_activity_phone,click_activity_num=self.data.get_data_first(self.data_font,page_name='activity')
        dic1['click_activity_num']=click_activity_num
        df_click_activity_goods_phone,click_activity_goods_num=self.data.get_data_xpath(self.data_font, df_click_activity_phone,'activity,goods_detail')
        dic1['click_activity_goods_num']=click_activity_goods_num
        return dic1

    # 我的页面--订单列表--订单详情--商品详情--立即购买--提交支付--付款完成--订单退款
    def my_page_refund(self):
        dic1={}
        df_my_page_phone,my_page_num=self.data.get_data_first(self.data_font,page_name='my_page')
        dic1['my_page_num']=my_page_num
        return dic1








if __name__ == '__main__':
    user=user_path()
    dic0=user.index_refund()
    print(dic0)
    dic1=user.category_refund()
    print(dic1)
    index_num=user.index_click_refund()
    print(index_num)
    dic2=user.index_search_refound()
    print(dic2)
    dic3=user.brand_refund()
    print(dic3)
    dic4=user.index_activity_refund()
    print(dic4)
    dic5=user.activity_refund()
    print(dic5)
    dic6=user.my_page_refund()
    print(dic6)

