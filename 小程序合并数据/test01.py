import os
import pandas as pd
import warnings
warnings.filterwarnings('ignore')
df1=pd.DataFrame()



path='订单导出表2021111560314'
list1=os.listdir(f'./data/{path}/')
for i in list1:
    try:
        x = pd.read_csv(open(f'./data/{path}/{i}', 'r', encoding='gbk'))
    except:
        x = pd.read_csv(open(f'./data/{path}/{i}', 'r', encoding='utf8'))
    df1 = pd.concat((df1, x),ignore_index=True)
df1.fillna(" ",inplace=True)
df1.to_excel('./data/合并数据/导出订单-9.xlsx',encoding='utf8',index=False)
print('done')


