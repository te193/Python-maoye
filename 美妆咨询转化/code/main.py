import pandas as pd
import re
import os
import warnings
from Sql.qfsql import qfsql
qf=qfsql()
warnings.filterwarnings('ignore')
def get_data():
    sql_xiao='''
    select
       number,
       title,
       status,
       click_num
    from mz_beauty_consulting
    '''
    sql_order_payment = f'''
           select distinct(order_no) as 'order_no',payment_result from mz_event_payment_report where date(created_at)>'2022-4-12'
           '''

    sql_maidian='''
    select
       phone_num,
       page_name,
       event_type,
       event_id,
       params
    from mz_event_front_report_202205 where phone_num in (select distinct phone_num from mz_event_front_report_202205 where page_name like 'msgCenter/beautyList' and date(from_unixtime(`timestamp`))  between '2022-5-13' and '2022-5-18')
    and date(from_unixtime(`timestamp`))  between '2022-5-13' and '2022-5-18' and phone_num!=0
    '''
    print('开始查询美妆咨询列表')
    data_xiao=qf.data_fetcher_xiaochengxu(sql_xiao)
    print('开始查询用户操作日志')
    if os.path.exists(f'../data/data_font.pkl'):
        print('开始读取原始数据')
        data_maidian = pd.read_pickle(f'../data/data_font.pkl')
        data_maidian['phone_num'] = data_maidian['phone_num'].apply(str)
        data_maidian.fillna('a', inplace=True)
        print('原始数据读取完毕！！')
    else:
        data_maidian=qf.data_fetcher_maidian(sql_maidian,chunksize=100000)
        data_maidian.to_pickle(f'../data/data_font.pkl')
    print('开始查询订单支付状态')
    data_order_payment=qf.data_fetcher_maidian(sql_order_payment)
    return data_xiao,data_maidian,data_order_payment

# 正则匹配数据
def get_data_re(df1,params='xpath',page_name='',event_id=''):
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
        return df2
    else:
        df1[params]='nan'
        return df1

# 正则匹配页面跳转方法
def get_data_re_xpath(df1,params=''):
    df1['temp']=df1['xpath'].map(lambda x:re.search(params,x))
    df1.fillna('b',inplace=True)
    df2=df1[df1['temp']!='b']
    return df2

# 按照天进行统计汇总
def get_data_phone_num(df1):
    df2 = pd.DataFrame(df1['phone_num'].unique())
    df2.columns = ['phone_num']
    return df2



# 页面跳转方法
def get_data_xpath(df1,df2,path='',page_name='goods_detail',page_id=''):
    if df2.shape[0]!=0:
        df_merge=pd.merge(df1,df2,on=['phone_num'],how='inner')
        df_merge=df_merge[df_merge['page_name']==page_name]
        # 调用正则方法
        df_merge_xpath = get_data_re(df_merge, params='xpath')
        df_merge_xpath = get_data_re_xpath(df_merge_xpath, params=path)
        df_merge_xpath = get_data_phone_num(df_merge_xpath)
        return df_merge_xpath

    else:
        return df2


def get_data_xpath_msg(df1,path='',page_name='goods_detail',page_id=''):
    df1_id=get_data_re(df1,params='id',page_name=page_name)
    df1_id=df1_id[df1_id['id']==page_id]
    df_xpath = get_data_re(df1_id, params='xpath',page_name=page_name)
    df_xpath = get_data_re_xpath(df_xpath, params=path)
    df_merge_xpath = get_data_phone_num(df_xpath)
    return df_merge_xpath


def get_data_click(df1,df2,click_thing='',page_name='goods_detail'):
    df_merge = pd.merge(df1, df2, on=['phone_num'], how='inner')
    df_merge = df_merge[df_merge['page_name'] == page_name]
    df_merge_click = df_merge[df_merge['event_id'] == click_thing]
    df_merge_click_phone=get_data_phone_num(df_merge_click)
    return df_merge_click_phone

# 提交订单方法
def get_data_confirm_order(df1,df2,path=''):
    df_path=get_data_xpath(df1,df2,path=path,page_name='confirm_order')
    df_merge = pd.merge(df1, df_path, on=['phone_num'], how='inner')
    df_merge_type=get_data_re(df_merge,params='sncode',page_name='confirm_order',event_id='click_and_pay')
    df_merge_type_phone = get_data_phone_num(df_merge_type)
    return df_merge_type_phone


# 支付成功方法
def get_data_pay_refund(df1,df2,df3,page_name='',params='',event_id=''):
    if df2.shape[0] !=0:
        df_merge = pd.merge(df1, df2, on=['phone_num'], how='inner')
        df_merge_order_no=get_data_re(df_merge,params=params,page_name=page_name,event_id=event_id)
        df_merge_order_no_merge = pd.merge(df_merge_order_no,df3,left_on=params,right_on='order_no', how='inner')
        df_merge_order_no_merge=df_merge_order_no_merge[df_merge_order_no_merge['payment_result']=='success']
        df_merge_order_no_pay = get_data_phone_num(df_merge_order_no_merge)
        return df_merge_order_no_pay
    else:
        return df2


# 活动页数据清洗方法
def activity_clearn(df1,df3,page_id=''):
    df_activity_phone = get_data_xpath_msg(df1,path=r'.*?(msgCenter\\/beautyList,)+activity', page_name='activity',page_id=page_id)
    df_activity_goods_phone = get_data_xpath(df1,df_activity_phone,path=r'.*?(msgCenter\\/beautyList,)+(activity,)+goods_detail',page_name='goods_detail')
    df_activity_goods_click_phone = get_data_click(df1, df_activity_goods_phone, click_thing='click_immediate_buy',page_name='goods_detail')
    df_activity_goods_confirm_phone = get_data_confirm_order(df1, df_activity_goods_click_phone,path=r'.*?(msgCenter\\/beautyList,)+(activity,)+(goods_detail,)+confirm_order')
    df_activity_goods_confirm_pay_phone= get_data_pay_refund(df1,df_activity_goods_confirm_phone,df3, page_name='confirm_order',params='sncode', event_id='click_and_pay')
    return df_activity_goods_confirm_pay_phone

def brand_clearn(df1,df3,page_id=''):
    df_activity_phone = get_data_xpath_msg(df1,path=r'.*?(msgCenter\\/beautyList,)+brand_detail', page_id=page_id)
    df_activity_goods_phone = get_data_xpath(df1,df_activity_phone,path=r'.*?(msgCenter\\/beautyList,)+(brand_detail,)+goods_detail',page_name='goods_detail')
    df_activity_goods_click_phone = get_data_click(df1, df_activity_goods_phone, click_thing='click_immediate_buy',page_name='goods_detail')
    df_activity_goods_confirm_phone = get_data_confirm_order(df1, df_activity_goods_click_phone,path=r'.*?(msgCenter\\/beautyList,)+(brand_detail,)+(goods_detail,)+confirm_order')
    df_activity_goods_confirm_pay_phone= get_data_pay_refund(df1,df_activity_goods_confirm_phone,df3, page_name='confirm_order',params='sncode', event_id='click_and_pay')
    return df_activity_goods_confirm_pay_phone







def main(data_maidian,data_order_payment,page_name='',page_id=''):
    if page_name=='activity':
        data_maidian_activity_click=activity_clearn(data_maidian,data_order_payment,page_id=page_id)
        return data_maidian_activity_click
    elif page_name=='brand_detail':
        data_maidian_brand_click = brand_clearn(data_maidian,data_order_payment,page_id=page_id)
        return data_maidian_brand_click



if __name__ == '__main__':
    data_xiao, data_maidian, data_order_payment = get_data()
    dic1={}
    data_beauty_list_activity=main(data_maidian,data_order_payment,page_name='activity',page_id='1292')
    dic1['skii']=data_beauty_list_activity.shape[0]
    data_beauty_list_activity_1=main(data_maidian,data_order_payment,page_name='activity',page_id='2306')
    dic1['修丽可']=data_beauty_list_activity_1.shape[0]
    data_beauty_list_brand_1=main(data_maidian,data_order_payment,page_name='brand_detail',page_id='524')
    dic1['德美乐嘉']=data_beauty_list_brand_1.shape[0]
    data_beauty_list_brand_2=main(data_maidian,data_order_payment,page_name='brand_detail',page_id='237')
    dic1['蔻驰']=data_beauty_list_brand_2.shape[0]
    print(dic1)
