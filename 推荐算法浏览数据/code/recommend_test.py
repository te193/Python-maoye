import pandas as pd
import math
from sklearn.model_selection import train_test_split
def data_loader():
    data_zong=pd.read_csv('../data/test01.csv')
    train,test=train_test_split(data_zong,test_size=0.2,random_state=666)
    return train,test

def user_cf(train):
    data_user_item=train.groupby('member_id')['spu_no'].apply('list').reset_index('spu_no_list')
    dict_user_item=dict(zip(data_user_item['member_id'],data_user_item['spu_no_list']))
