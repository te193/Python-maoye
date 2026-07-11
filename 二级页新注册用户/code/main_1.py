import pandas as pd
import numpy as np
import warnings
import os
import re
from Sql.qfsql import qfsql
qf=qfsql()
warnings.filterwarnings('ignore')

def data_loader():
    sql_new_member_mobile='''
    select mm.mobile,mm.created_at from mz_member mm where date(mm.created_at) between '2022-6-1' and '2022-6-1'
    '''
    sql_member_device_id='''
    select device_id,phone_num from mz_event_front_report_202206 where date(from_unixtime(timestamp)) between '2022-6-1' and '2022-6-1' group by device_id,phone_num
    '''
    sql_front_report='''
    select phone_num,device_id,page_name,event_id,params,from_unixtime(timestamp) from mz_event_front_report_202206 where date(from_unixtime(timestamp)) between '2022-6-1' and '2022-6-1'
    '''
    data_new_memeber_mobile=qf.data_fetcher_xiaochengxu(sql_new_member_mobile)
    data_member_device_id=qf.data_fetcher_maidian(sql_member_device_id,chunksize=100000)
    data_front_report=qf.data_fetcher_maidian(sql_front_report,chunksize=100000)
    return data_new_memeber_mobile,data_member_device_id,data_front_report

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


def data_clearn():
    data_new_memeber_mobile,data_member_device_id,data_front_report=data_loader()
    # 获取新注册的用户的设备id
    data_new_member_device_id=pd.merge(data_new_memeber_mobile,data_member_device_id,left_on=['mobile'],right_on=['phone_num'],how='inner')
    # 获取各个活动页面的活动id
    data_front_report_activity_id=get_data_re(data_front_report,params='id',page_name='activity')
    # 按照设备id进行新注册的用户访问的活动页面
    data_front_activity_id_device_id_new_member = pd.merge(data_new_member_device_id, data_front_report_activity_id,on=['device_id'], how='inner')
    # 找出特定活动页面
    df1 = data_front_activity_id_device_id_new_member[data_front_activity_id_device_id_new_member["id"] == "2510"]
    # 返回访问这个页面是处于未注册状态下的用户长度
    return len(df1[df1['phone_num_y']=='0']['mobile'].unique())

if __name__ == '__main__':
    print(data_clearn())
