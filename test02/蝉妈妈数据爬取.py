import requests
import pandas as pd
import time

headers ={
    'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36',
    'cookie': 'Qs_lvt_411649=1633771181%2C1649743841%2C1649991803; Qs_pv_411649=2132407865121461500%2C3924453071275628000%2C2085846951468411400%2C2786026134782613500%2C1022204919653911600; CMM_A_C_ID=e0ef006b-eb84-11ec-b32b-26e2fd6bc1ef; Hm_lvt_1f19c27e7e3e3255a5c79248a7f4bdf1=1654051837,1655088977,1655171649; LOGIN-TOKEN-FORSNS=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhcHBJZCI6MTAwMDAsImV4cGlyZV90aW1lIjoxNjU1NzUxNjAwLCJpYXQiOjE2NTUxNzI1NTMsImlkIjo0NDg3MDg1fQ.2Ki6ISLU5KpMTQlurb2nwE2GjiPbcvTJENtlhQaHrmw; Hm_lpvt_1f19c27e7e3e3255a5c79248a7f4bdf1=1655175527'
}

url = 'https://api-service.chanmama.com/v1/brand/detail/products?brand_code=0267368897217&keyword=&big_category=&first_category=&second_category=&page=1&size=100&sort=volume&gmv_range=0-3100&order_by=desc&start_time=2022-05-15&end_time=2022-06-13'
dic1={
    'title':[],
    'price':[],
    'quantity':[],
    'amount':[],
    'day_pv_count':[],
    'conversion_rate':[]
}
response=requests.get(url,headers=headers)
data=response.json()['data']['list']
for lis in data:
    item_name = lis['title']
    item_price = lis['price']
    item_quantity=lis['volume']
    item_amount = lis['amount']
    item_day_pv_count = lis['day_pv_count']
    item_conversion_rate = lis['conversion_rate']
    dic1['title'].append(item_name)
    dic1['price'].append(item_price)
    dic1['quantity'].append(item_quantity)
    dic1['amount'].append(item_amount)
    dic1['day_pv_count'].append(item_day_pv_count)
    dic1['conversion_rate'].append(item_conversion_rate)
    time.sleep(0.3)

for i in dic1.keys():
    print(len(dic1[i]))
df=pd.DataFrame(dic1,columns=dic1.keys())
df.to_excel('抖音迪奥.xlsx',index=False)