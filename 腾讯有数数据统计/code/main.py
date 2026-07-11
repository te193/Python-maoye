import os
import pandas as pd
import time
import threading
from public_class_sql import Data_loader

data_loader=Data_loader()


def data_index_activity_uv(date1,date2,month):
    dic1={}
    # 首页uv
    dic1['首页uv']=data_loader.index_uv(date1,date2,month)['count(distinct phone_num)'].values[0]
    dic1['首页-商详uv']=data_loader.index_goods_detail_uv(date1,date2,month)['count(distinct phone_num)'].values[0]
    dic1['主会场uv']=data_loader.activity_uv(date1,date2,'3087',month)['count(distinct phone_num)'].values[0]
    dic1['主会场uv']+=data_loader.activity_uv(date1,date2,'3030',month)['count(distinct phone_num)'].values[0]
    dic1['主会场uv']+=data_loader.activity_uv(date1,date2,'3028',month)['count(distinct phone_num)'].values[0]
    dic1['主会场uv']+=data_loader.activity_uv(date1,date2,'3022',month)['count(distinct phone_num)'].values[0]
    dic1['主会场uv']+=data_loader.activity_uv(date1,date2,'2980',month)['count(distinct phone_num)'].values[0]
    dic1['主会场uv']+=data_loader.activity_uv(date1,date2,'2952',month)['count(distinct phone_num)'].values[0]
    dic1['主会场跳转uv']=data_loader.activity_goods_detail_uv(date1,date2,'3087',month)['count(distinct phone_num)'].values[0]
    dic1['主会场跳转uv']+=data_loader.activity_goods_detail_uv(date1,date2,'3030',month)['count(distinct phone_num)'].values[0]
    dic1['主会场跳转uv']+=data_loader.activity_goods_detail_uv(date1,date2,'3028',month)['count(distinct phone_num)'].values[0]
    dic1['主会场跳转uv']+=data_loader.activity_goods_detail_uv(date1,date2,'3022',month)['count(distinct phone_num)'].values[0]
    dic1['主会场跳转uv']+=data_loader.activity_goods_detail_uv(date1,date2,'2980',month)['count(distinct phone_num)'].values[0]
    dic1['主会场跳转uv']+=data_loader.activity_goods_detail_uv(date1,date2,'2952',month)['count(distinct phone_num)'].values[0]
    dic1['商详uv']=data_loader.index_uv(date1,date2,month,page_name='goods_detail')['count(distinct phone_num)'].values[0]
    dic1['商详下单uv']=data_loader.goods_detail_uv(date1,date2,month)['count(distinct phone_num)'].values[0]
    print(dic1)
    df1=pd.DataFrame(dic1,index=['uv']).T
    df1.to_csv(f'../{date1}-{date2}-首页-商详跳转.csv')
    print(f'{date1}-{date2}-首页 done')


def data_category_entrance_uv(date1,date2,month):
    dic1={}
    dic2={}
    dic3={}
    # dic1['人气美妆uv']=data_loader.category_uv(date1,date2,'2701',1,month)['count(distinct phone_num)'].values[0]
    dic1['人气美妆uv']=data_loader.category_uv(date1,date2,'2701',month)['count(distinct phone_num)'].values[0]
    # dic1['护肤uv']=data_loader.category_uv(date1,date2,'1611',2,month)['count(distinct phone_num)'].values[0]
    # dic1['护肤uv']=data_loader.category_uv(date1,date2,'1611',month)['count(distinct phone_num)'].values[0]
    dic1['护肤uv']=data_loader.category_uv(date1,date2,'3015',month)['count(distinct phone_num)'].values[0]
    # dic1['彩妆uv']=data_loader.category_uv(date1,date2,'1610',month)['count(distinct phone_num)'].values[0]
    # dic1['彩妆uv']+=data_loader.category_uv(date1,date2,'1610',2,month)['count(distinct phone_num)'].values[0]
    dic1['香氛uv']+=data_loader.category_uv(date1,date2,'3060',month)['count(distinct phone_num)'].values[0]
    # dic1['彩妆uv']+=data_loader.category_uv(date1,date2,'3060',3,month)['count(distinct phone_num)'].values[0]
    # dic1['香氛uv']=data_loader.category_uv(date1,date2,'3060',month)['count(distinct phone_num)'].values[0]
    dic1['香氛uv']=data_loader.category_uv(date1,date2,'1614',month)['count(distinct phone_num)'].values[0]
    # dic1['男士uv']=data_loader.category_uv(date1,date2,'1612',5,month)['count(distinct phone_num)'].values[0]
    dic1['男士uv']=data_loader.category_uv(date1,date2,'1612',month)['count(distinct phone_num)'].values[0]
    dic1['男士uv']+=data_loader.category_uv(date1,date2,'3175',month)['count(distinct phone_num)'].values[0]
    # dic1['洗护uv']=data_loader.category_uv(date1,date2,'1613',6,month)['count(distinct phone_num)'].values[0]
    dic1['洗护uv']=data_loader.category_uv(date1,date2,'1613',month)['count(distinct phone_num)'].values[0]
    dic1['洗护uv']+=data_loader.category_uv(date1,date2,'3196',month)['count(distinct phone_num)'].values[0]
    print('dic1:',dic1)

    dic2['护肤gmv']=data_loader.category_entrance_amount(date1,date2,'1611','8月')[0]
    dic3['护肤下单人数']=data_loader.category_entrance_amount(date1,date2,'1611','8月')[1]
    dic2['护肤gmv']+=data_loader.category_entrance_amount(date1,date2,'1611','6月护肤')[0]
    dic3['护肤下单人数']+=data_loader.category_entrance_amount(date1,date2,'1611','6月护肤')[1]
    dic2['护肤gmv'] += data_loader.category_entrance_amount(date1, date2, '3015', '更多套装')[0]
    dic3['护肤下单人数'] += data_loader.category_entrance_amount(date1, date2, '3015', '更多套装')[1]
    dic2['彩妆gmv']=data_loader.category_entrance_amount(date1,date2,'1610','9月彩妆')[0]
    dic3['彩妆下单人数']=data_loader.category_entrance_amount(date1,date2,'1610','9月彩妆')[1]
    dic2['彩妆gmv'] += data_loader.category_entrance_amount(date1, date2, '3060', '商品')[0]
    dic3['彩妆下单人数'] += data_loader.category_entrance_amount(date1, date2, '3060', '商品')[1]
    dic2['香氛gmv']=data_loader.category_entrance_amount(date1,date2,'1614','6月香氛')[0]
    dic3['香氛下单人数']=data_loader.category_entrance_amount(date1,date2,'1614','6月香氛')[1]
    dic2['男士gmv']=data_loader.category_entrance_amount(date1,date2,'1612','5月男士')[0]
    dic3['男士下单人数']=data_loader.category_entrance_amount(date1,date2,'1612','5月男士')[1]
    dic2['男士gmv']+=data_loader.category_entrance_amount(date1,date2,'1612','6月男士')[0]
    dic3['男士下单人数']+=data_loader.category_entrance_amount(date1,date2,'1612','6月男士')[1]
    dic2['男士gmv']+=data_loader.category_entrance_amount(date1,date2,'1612','男士')[0]
    dic3['男士下单人数']+=data_loader.category_entrance_amount(date1,date2,'1612','男士')[1]
    dic2['男士gmv'] += data_loader.category_entrance_amount(date1, date2, '3175', '123')[0]
    dic3['男士下单人数'] += data_loader.category_entrance_amount(date1, date2, '3175', '123')[1]
    dic2['洗护gmv']=data_loader.category_entrance_amount(date1,date2,'1613','6月洗护')[0]
    dic3['洗护下单人数']=data_loader.category_entrance_amount(date1,date2,'1613','6月洗护')[1]
    dic2['洗护gmv']+=data_loader.category_entrance_amount(date1,date2,'1613','洗护')[0]
    dic3['洗护下单人数']+=data_loader.category_entrance_amount(date1,date2,'1613','洗护')[1]
    dic2['人气美妆gmv'],dic3['人气美妆人数']=data_loader.category_entrance_amount(date1,date2,'2701','13')
    # dic2['人气美妆gmv'],dic3['下单人数']=data_loader.renqi_amount(date1,date2)['sum(amount)'].values[0],data_loader.renqi_amount(date1,date2)['member_number'].values[0]
    print('dic2:', dic2)
    print('dic3:', dic3)

    df1 = pd.DataFrame(dic1, index=['uv']).T
    df2 = pd.DataFrame(dic2, index=['gmv']).T
    df3 = pd.DataFrame(dic3, index=['下单人数']).T
    # df1.reset_index(inplace=True)
    # df1.columns = ['页面', 'uv']
    # print(df1)
    # df1 = df2.groupby(['页面'])['uv'].sum()
    # df2.reset_index(inplace=True)
    # df2.columns=['页面','gmv']
    # df2=df2.groupby('页面')['gmv'].sum()
    # df3.reset_index(inplace=True)
    # df3.columns = ['页面', '下单人数']
    # df3 = df3.groupby('页面')['gmv'].sum()

    df1.to_csv(f'../{date1}-{date2}-频道uv.csv')
    df2.to_csv(f'../{date1}-{date2}-频道gmv.csv')
    df3.to_csv(f'../{date1}-{date2}-频道下单人数.csv')
    print(f'{date1}-{date2}-频道页 done')


def data_category_entrance_uv_spu(date1,date2,month):
    dic1 = {}
    dic1['人气美妆uv'] = data_loader.spu_no_uv(date1,date2,'2701','13')
    dic1['护肤uv'] = data_loader.spu_no_uv(date1,date2,'1611','7月护肤')
    dic1['护肤uv'] = data_loader.spu_no_uv(date1,date2,'1611','8月')
    dic1['彩妆uv'] = data_loader.spu_no_uv(date1,date2,'1610','7月彩妆')
    dic1['香氛uv'] = data_loader.spu_no_uv(date1,date2,'1614','6月香氛')
    dic1['男士uv'] = data_loader.spu_no_uv(date1,date2,'1612','6月男士')
    dic1['男士uv'] = data_loader.spu_no_uv(date1,date2,'1612','5月男士')
    dic1['男士uv'] = data_loader.spu_no_uv(date1,date2,'1612','男士')
    dic1['洗护uv'] = data_loader.spu_no_uv(date1,date2,'1613','6月洗护')
    dic1['洗护uv'] = data_loader.spu_no_uv(date1,date2,'1613','洗护')
    print('dic1:', dic1)
    df1 = pd.DataFrame(dic1, index=['uv']).T
    df1.reset_index(inplace=True)
    df1.columns = ['页面', 'uv']
    df1 = df1.groupby('页面')['gmv'].sum()

    df1.to_csv(f'../{date1}-{date2}-频道uv_spu.csv')



def _run1():
    list1 = []
    list2 = []
    t1 = threading.Thread(target=data_index_activity_uv, args=('2022-9-1','2022-9-30','09',))
    list1.append(t1)
    # t2 = threading.Thread(target=data_index_activity_uv, args=('2022-6-1', '2022-6-19', '06',))
    # list1.append(t2)
    # t3 = threading.Thread(target=data_index_activity_uv, args=('2022-6-1', '2022-6-30', '06',))
    # list1.append(t3)
    t4 = threading.Thread(target=data_category_entrance_uv, args=('2022-9-1','2022-9-30','09',))
    list1.append(t4)
    # t5 = threading.Thread(target=data_category_entrance_uv_spu, args=('2022-8-1','2022-8-31','08',))
    # list1.append(t5)
    for i in list1:
        i.start()
        list2.append(i)
    for j in list2:
        j.join()

def _run2(date1,date2):
    dic1 = {}
    dic2 = {}
    dic3 = {}
    dic1['6月份'] = data_loader.activity_uv('2022-6-29', '2022-6-30', '2691', '06')['count(distinct phone_num)'].values[0]
    dic1['7月份'] = data_loader.activity_uv('2022-7-1', '2022-7-13', '2691', '07')['count(distinct phone_num)'].values[0]
    dic2['gmv'], dic3['下单人数'] = data_loader.category_entrance_amount('2022-6-29', '2022-7-13', '2691', '3')
    df1 = pd.DataFrame(dic1, index=['uv']).T
    df2 = pd.DataFrame(dic2, index=['gmv']).T
    df3 = pd.DataFrame(dic3, index=['下单人数']).T
    df1.to_csv(f'../{date1}-{date2}-频道uv.csv')
    df2.to_csv(f'../{date1}-{date2}-频道gmv.csv')
    df3.to_csv(f'../{date1}-{date2}-频道下单人数.csv')
    print(f'{date1}-{date2}-频道页 done')

if __name__ == '__main__':
    time_start=time.time()
    _run1()
    # data_category_entrance_uv_spu('2022-6-1', '2022-6-30', '06')
    # _run2('2022-6-29', '2022-6-30')
    # 程序结束执行的时间
    time_end = time.time()
    # 计算程序执行所需时间
    print("程序运行时间：%.2f s" % (time_end-time_start))