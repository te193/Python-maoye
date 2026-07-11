import os
import pandas as pd
import warnings
warnings.filterwarnings('ignore')
df1=pd.DataFrame()

list1=os.listdir(f'./data/原始数据/')

for i in list1:
    df1 = pd.read_excel(f'./data/原始数据/{i}')
    # df1.reset_index(inplace=True)
    df1.iloc[:,0]=df1.iloc[:,0].astype(str)
    # print(df1.head())
    df2=pd.DataFrame()
    df2['时间1'] = df1.iloc[:,0].apply(lambda x: x[:16])
    df2['数值1'] = df1.iloc[:,2]
    df2.drop_duplicates(subset=['时间1'], inplace=True)
    df2.reset_index(drop=True, inplace=True)
    df3=pd.concat((df1,df2),axis=1)
    df3.to_excel(f'./data/去重后的数据/{i}',encoding='utf8',index=False)
    print(f'{i}处理完成！！！')