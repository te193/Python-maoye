import os
import pandas as pd
import time
import threading
from public_class import GetData
from activity_class import activity_path
from uesr_date_class import user_path
from uesr_data_cart_class import user_path_cart

date1='2022-11-14'
date2='2022-11-30'
x='mz_event_front_report_202211'
dic1_all={}
dic2_all={}
data=GetData(date1,date2,x)
data_font,data_payment=data.get_data_sql()
data_ad_click=data.get_data_ad_click()
user_data=user_path(data,data_font,data_payment)
user_data_cart=user_path_cart(data,data_font,data_payment)
activity_data=activity_path(data,data_font,data_payment,data_ad_click)


#获取页面的访问次数
def page_click(data):
    dic1={}
    dic1['首页']=data[data['page_name']=='index'].shape[0]
    dic1['商品详情页']=data[data['page_name']=='goods_detail'].shape[0]
    dic1['立即购买']=data[data['event_id']=='click_immediate_buy'].shape[0]
    dic1['提交支付']=data[data['page_name']=='confirm_order'].shape[0]
    dic1['支付完成']=data[data['event_id']=='click_and_pay'].shape[0]
    dic1['订单退款']=data[(data['page_name']=='refund_all_goods')|(data['page_name']=='refund_one_good')].shape[0]
    dic1['添加购物车']=data[data['event_id']=='add_product_to_cart'].shape[0]
    dic1['购物车']=data[data['page_name']=='cart'].shape[0]
    dic1['点击购买_购物车']=data[data['event_id']=='click_settlement'].shape[0]
    dic1['首页弹窗']=data[data['event_id']=='click_bounce_window'].shape[0]
    dic1['活动页']=data[data['page_name']=='activity'].shape[0]
    dic1['分类页']=data[data['page_name']=='category'].shape[0]
    dic1['分类详情']=data[data['page_name']=='category_detail'].shape[0]
    dic1['搜索']=data[data['page_name']=='hot_search_keywords'].shape[0]
    dic1['品牌页']=data[data['page_name']=='brand'].shape[0]
    dic1['品牌详情页']=data[data['page_name']=='brand_detail'].shape[0]
    dic1['我的页面']=data[data['page_name']=='my_page'].shape[0]
    dic1['我的订单']=data[data['page_name']=='my_order'].shape[0]
    dic1['订单详情页']=data[data['page_name']=='order_detail'].shape[0]
    dic1['分类页广告位']=0
    return pd.DataFrame(dic1,index=['访问次数'])


# 获取广告位的点击次数
def get_modle_click(df1,df2):
    dic1={}
    dic1['分类页广告位']=data.ad_click(df1,df2,advertising='149914',num_=2)
    dic1['我的页面广告位']=data.ad_click(df1,df2,advertising='131781',num_=2)
    dic1['支付成功广告位']=data.ad_click(df1,df2,advertising='119594',num_=2)
    dic1['首页底部悬浮']=data.ad_click(df1,df2,advertising='129860',num_=2)
    dic1['首页中部悬浮']=data.ad_click(df1,df2,advertising='188159',num_=2)
    dic1['首页右上角悬浮']=data.ad_click(df1,df2,advertising='122607',num_=2)
    dic1['品牌详情页广告']=data.ad_click(df1,df2,advertising='158551',num_=2)
    dic1['首页弹窗广告']=data.ad_click(df1,df2,advertising='165250',num_=2)
    dic1['购物车广告']=data.ad_click(df1,df2,advertising='107164',num_=2)
    data1=pd.DataFrame(dic1,index=['访问次数']).T
    if not os.path.exists(f'../data/save_data/{date1}-{date2}'):
        os.makedirs(f'../data/save_data/{date1}-{date2}')
    data1.to_excel(f'../data/save_data/{date1}-{date2}/广告位访问次数.xlsx')
    return data1


def save_data_1(dic1={},data_name=''):
    if not os.path.exists(f'../data/save_data/{date1}-{date2}'):
        os.makedirs(f'../data/save_data/{date1}-{date2}')
    with pd.ExcelWriter(f'../data/save_data/{date1}-{date2}/{data_name}.xlsx') as witer:
        for k, v in dic1.items():
            v.to_excel(witer, sheet_name=k)
            print(f'{k}保存完成！！！')


def index_refund(df3):
    df1=user_data.index_refund()
    df2=user_data_cart.index_refund()
    # print(df3)
    df1['访问次数']=df3[['首页','商品详情页','立即购买','提交支付','支付完成','订单退款']].T.values
    df2['访问次数']=df3[['首页','商品详情页','添加购物车','购物车','点击购买_购物车','提交支付','支付完成','订单退款']].T.values
    dic1_all['首页']=data.save_data2(df1,df2,sheet_name='首页-退款')

def index_window_refund(df3):
    df1=user_data.index_click_refund()
    df2=user_data_cart.index_click_refund()
    df1['访问次数'] = df3[['首页弹窗', '活动页','商品详情页','立即购买', '提交支付', '支付完成', '订单退款']].T.values
    df2['访问次数'] = df3[['首页弹窗', '活动页','商品详情页', '添加购物车', '购物车', '点击购买_购物车', '提交支付', '支付完成', '订单退款']].T.values
    dic1_all['首页弹窗']=data.save_data2(df1,df2,sheet_name="首页弹窗-退款")

def category_refund(df3):
    df1=user_data.category_refund()
    df2=user_data_cart.category_refund()
    df1['访问次数'] = df3[['分类页', '分类详情', '商品详情页', '立即购买', '提交支付', '支付完成', '订单退款']].T.values
    df2['访问次数'] = df3[['分类页', '分类详情', '商品详情页', '添加购物车', '购物车', '点击购买_购物车', '提交支付', '支付完成', '订单退款']].T.values
    dic1_all['分类页']=data.save_data2(df1,df2,sheet_name='分类-退款')

def index_search_refund(df3):
    df1=user_data.index_search_refound()
    df2=user_data_cart.index_search_refound()
    df1['访问次数'] = df3[['首页', '搜索', '商品详情页', '立即购买', '提交支付', '支付完成', '订单退款']].T.values
    df2['访问次数'] = df3[['首页', '搜索', '商品详情页', '添加购物车', '购物车', '点击购买_购物车', '提交支付', '支付完成', '订单退款']].T.values
    dic1_all['搜索页']=data.save_data2(df1,df2,sheet_name='搜索-退款')

def brand_refund(df3):
    df1=user_data.brand_refund()
    df2=user_data_cart.brand_refund()
    df1['访问次数'] = df3[['品牌页', '品牌详情页', '商品详情页', '立即购买', '提交支付', '支付完成', '订单退款']].T.values
    df2['访问次数'] = df3[['品牌页', '品牌详情页', '商品详情页', '添加购物车', '购物车', '点击购买_购物车', '提交支付', '支付完成', '订单退款']].T.values
    dic1_all['品牌页']=data.save_data2(df1,df2,sheet_name='品牌页-退款')

def index_activity_refund(df3):
    df1=user_data.index_activity_refund()
    df2=user_data_cart.index_activity_refund()
    df1['访问次数'] = df3[['首页', '活动页', '商品详情页', '立即购买', '提交支付', '支付完成', '订单退款']].T.values
    df2['访问次数'] = df3[['首页', '活动页', '商品详情页', '添加购物车', '购物车', '点击购买_购物车', '提交支付', '支付完成', '订单退款']].T.values
    dic1_all['首页活动页']=data.save_data2(df1,df2,sheet_name='首页活动页-退款')

def activity_refund(df3):
    df1=user_data.activity_refund()
    df2=user_data_cart.activity_refund()
    df1['访问次数'] = df3[['活动页', '商品详情页', '立即购买', '提交支付', '支付完成', '订单退款']].T.values
    df2['访问次数'] = df3[['活动页', '商品详情页', '添加购物车', '购物车', '点击购买_购物车', '提交支付', '支付完成', '订单退款']].T.values
    dic1_all['广告位']=data.save_data2(df1,df2,sheet_name='活动页-退款')
    # return data.save_data2(df1,df2,sheet_name='活动页-退款')

def my_page_refund(df3):
    df1=user_data.my_page_refund()
    df2=user_data_cart.my_page_refund()
    df1['访问次数'] = df3[['我的页面', '我的订单','订单详情页', '商品详情页', '立即购买', '提交支付', '支付完成', '订单退款']].T.values
    df2['访问次数'] = df3[['我的页面', '我的订单','订单详情页', '商品详情页', '添加购物车', '购物车', '点击购买_购物车', '提交支付', '支付完成', '订单退款']].T.values
    dic1_all['我的页面']=data.save_data2(df1,df2,sheet_name='我的页面-退款')


def cart_refund(df3):
    df1=user_data_cart.cart_refund()
    df1['访问次数'] = df3[['购物车', '点击购买_购物车', '提交支付', '支付完成', '订单退款']].T.values
    dic1_all['购物车页面']=data.save_data2(df1,sheet_name='购物车页面-退款')
    # return data.save_data2(df1,sheet_name='购物车页面-退款')


def category_activity_refund():
    df1,df2=activity_data.activity_refund(advertising='149914',page_name='category',sheet_name='分类页广告位',ad_model='分类页广告')
    dic2_all['分类页广告位']=data.save_data2(df1,df2,sheet_name='分类页广告位')

def my_page_activity_refund():
    df1,df2=activity_data.activity_refund(advertising='131781',page_name='my_page',sheet_name='我的页面广告位',ad_model='我的页面广告')
    dic2_all['我的页面广告位']=data.save_data2(df1,df2,sheet_name='我的页面广告位')


def pay_result_activity_refund():
    df1,df2=activity_data.activity_refund(advertising='119594',page_name='pay_result_list',sheet_name='支付结果广告位',ad_model='支付结果广告')
    dic2_all['支付结果页广告位']=data.save_data2(df1,df2,sheet_name='支付结果页广告位')

def brand_detail_activity_refund():
    df1, df2 = activity_data.activity_refund(advertising='158551', page_name='brand_detail', sheet_name='品牌详情广告位',ad_model='品牌详情广告')
    dic2_all['品牌详情广告位']=data.save_data2(df1,df2,sheet_name='品牌详情广告位')

def index_rotation_activity_refund():
    df1, df2 = activity_data.activity_refund(advertising='165250', page_name='index', sheet_name='首页弹窗广告位',ad_model='首页弹窗广告')
    dic2_all['首页弹窗广告位']=data.save_data2(df1,df2,sheet_name='首页弹窗广告位')

def index_ad_middle_refund():
    df1,df2=activity_data.activity_refund(advertising='188159',page_name='index',sheet_name='中部悬浮广告位',ad_model='首页中部悬浮广告')
    dic2_all['中部悬浮广告位']=data.save_data2(df1,df2,sheet_name='中部悬浮广告位')

def cart_ad_refund():
    df1,df2=activity_data.activity_refund(advertising='107164',page_name='cart',sheet_name='购物车广告位',ad_model='购物车广告')
    dic2_all['购物车广告位']=data.save_data2(df1,df2,sheet_name='购物车广告位')

def index_ad_bottom_refund():
    df1,df2=activity_data.activity_refund(advertising='129860',page_name='index',sheet_name='底部浮广告位',ad_model='底部悬浮广告')
    dic2_all['底部浮广告位']=data.save_data2(df1,df2,sheet_name='底部浮广告位')

def index_ad_top_right_refund():
    df1,df2=activity_data.activity_refund(advertising='122607',page_name='index',sheet_name='右上角浮广告位',ad_model='右上角悬浮广告')
    dic2_all['右上角浮广告位']=data.save_data2(df1,df2,sheet_name='右上角浮广告位')



def _run():
    list1=[]
    list2=[]
    print(data_font.head())
    df1 = pd.DataFrame(page_click(data_font))
    t1=threading.Thread(target=index_refund,args=(df1,))
    list1.append(t1)
    t2=threading.Thread(target=index_window_refund,args=(df1,))
    list1.append(t2)
    t3=threading.Thread(target=category_refund,args=(df1,))
    list1.append(t3)
    t4=threading.Thread(target=brand_refund,args=(df1,))
    list1.append(t4)
    t5=threading.Thread(target=index_activity_refund,args=(df1,))
    list1.append(t5)
    t6=threading.Thread(target=index_search_refund,args=(df1,))
    list1.append(t6)
    t7=threading.Thread(target=activity_refund,args=(df1,))
    list1.append(t7)
    t8=threading.Thread(target=my_page_refund,args=(df1,))
    list1.append(t8)
    t9 = threading.Thread(target=cart_refund, args=(df1,))
    list1.append(t9)
    for i in list1:
        i.start()
        list2.append(i)
    for j in list2:
        j.join()

def _run2():
    category_activity_refund()
    my_page_activity_refund()
    pay_result_activity_refund()
    brand_detail_activity_refund()
    index_rotation_activity_refund()
    index_ad_middle_refund()
    cart_ad_refund()
    index_ad_bottom_refund()
    index_ad_top_right_refund()
    get_modle_click(data_font,data_ad_click)


if __name__ == '__main__':
    time_start=time.time()
    _run()
    _run2()
    save_data_1(dic1=dic1_all,data_name='data')
    save_data_1(dic1=dic2_all,data_name='data_广告位')
    # category_activity_refund()
    # print(dic2_all)
    # data=get_modle_click(data_font,data_ad_click)
    # data.to_excel(f'../data/sve_data/{date1}-{date2}/广告位访问次数.xlsx')
    # print(data)
    # print(activity_refund(pd.DataFrame(page_click(data_font))))
    # 程序结束执行的时间
    time_end = time.time()
    # 计算程序执行所需时间
    print("程序运行时间：%.2f s" % (time_end-time_start))





