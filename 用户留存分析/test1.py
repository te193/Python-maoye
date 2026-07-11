import os
import sys
import threading
import time

import pandas as pd
import numpy as np
import warnings
import re
import datetime
from sqlalchemy import create_engine
from Sql.qfsql import qfsql

warnings.filterwarnings('ignore')
qf=qfsql()




def new_member():
    sql1="""select 
    id,
    mobile,
    date_format(created_at,'%Y-%m') as 'date' from mz_member mm where date(created_at) 
    between '2022-1-1' and '2022-10-31' 
    group by mobile"""
    return qf.data_fetcher_xiaochengxu(sql1)

def member_visit(month):
    sql2=f"""
    select distinct phone_num from mz_event_front_report_2022{month} where phone_num!=0
    """
    return qf.data_fetcher_maidian(sql2)


def member_visit_login(month):
    sql2=f"""
select distinct member_id from mz_member_login_log_2022{month}
"""
    return qf.data_fetcher_member_login(sql2)

def clearn_data(df1,month1,month2):
    dic1={}
    print(df1.head(2))
    # data_visit=member_visit(month2)
    data_visit=member_visit_login(month2)
    print(data_visit.head(1))
    dic1[f'{month1}月新增人数']=df1.shape[0]
    dic1[f'{month2}月访问人数']=data_visit.shape[0]
    # df2=pd.merge(df1,data_visit,left_on='mobile',right_on='phone_num',how='inner')
    df2=pd.merge(df1,data_visit,left_on='id',right_on='member_id',how='inner')
    dic1[f'{month1}-{month2}留存人数']=df2.shape[0]
    data1=pd.DataFrame(dic1,index=['人数']).T
    data1.to_csv(f'./data/{month1}-{month2}留存人数.csv')
    print(f'{month1}-{month2}   done')


if __name__ == '__main__':
    df=new_member()
    list1=[]
    list2=[]
    # clearn_data(df[df['date']=='2022-01'],'01','02')
    # clearn_data(df[df['date']=='2022-02'],'02','03')
    # clearn_data(df[df['date']=='2022-03'],'03','04')
    # clearn_data(df[df['date']=='2022-04'],'04','05')
    # clearn_data(df[df['date']=='2022-05'],'05','06')
    # clearn_data(df[df['date']=='2022-01'],'01','07')
    # clearn_data(df[df['date']=='2022-02'],'02','08')
    # clearn_data(df[df['date']=='2022-03'],'03','09')
    # clearn_data(df[df['date']=='2022-04'],'04','10')
    # clearn_data(df[df['date']=='2022-05'],'05','11')

    t1=threading.Thread(target=clearn_data,args=(df[df['date']=='2022-04'],'04','05',))
    list1.append(t1)
    t2=threading.Thread(target=clearn_data,args=(df[df['date']=='2022-05'],'05','06',))
    list1.append(t2)
    t3=threading.Thread(target=clearn_data,args=(df[df['date']=='2022-01'],'01','07',))
    list1.append(t3)
    t4=threading.Thread(target=clearn_data,args=(df[df['date']=='2022-02'],'02','08',))
    list1.append(t4)
    t5=threading.Thread(target=clearn_data,args=(df[df['date']=='2022-03'],'03','09',))
    list1.append(t5)
    t6=threading.Thread(target=clearn_data,args=(df[df['date']=='2022-04'],'04','10',))
    list1.append(t6)
    t7=threading.Thread(target=clearn_data,args=(df[df['date']=='2022-05'],'05','11',))
    list1.append(t7)
    for i in list1:
        i.start()
        list2.append(i)
    for j in list2:
        j.join()
