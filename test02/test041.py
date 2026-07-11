import requests
import pandas as pd

headers ={
    'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36',
    'Cookie':'_ga=GA1.2.375632066.1634799139; AGL_USER_ID=773dc932-99b5-4bd0-bdda-c1922402cd7f; is_new=1; _gid=GA1.2.2001831990.1635130410; Hm_lvt_cdfb35f92929b99ae60e80a03194be56=1634897179,1634897197,1635130410,1635212882; Qs_lvt_391017=1634799138%2C1634897179%2C1634897197%2C1635130409%2C1635212882; mediav=%7B%22eid%22%3A%22149777%22%2C%22ep%22%3A%22%22%2C%22vid%22%3A%22D.%3AzB6ADb58Vlcspbssg%22%2C%22ctn%22%3A%22%22%2C%22vvid%22%3A%22D.%3AzB6ADb58Vlcspbssg%22%2C%22_mvnf%22%3A1%2C%22_mvctn%22%3A0%2C%22_mvck%22%3A0%2C%22_refnf%22%3A0%7D; mjcc=afb777326c7c5a215c8b5033fa2a3c4bb9c2d2e9; event=login; userSource=2.0; en-va=prod; only_mobile=15028179652; user=996234; mobile=15028179652; nick=%E5%96%B5%E5%B8%95%E6%96%AF%EF%BD%9E; id=996234; signup_time=2021-10-21%2014%3A54%3A25; business_type=%E7%94%B5%E5%95%86%E5%85%AC%E5%8F%B8; kj_expire_date=2021-10-26; kj_order_date=2021-10-26; kj_status=%E6%9C%89%E6%95%88; kj_version=%E8%B7%A8%E5%A2%83%E7%94%B5%E5%95%86%E9%9D%92%E9%93%9C%E4%BC%9A%E5%91%98; Qs_pv_391017=3063309560438186000%2C4515320694097885000%2C3981707227277575000%2C871816148080746400%2C2767989170523357700; t_auth=47cd15a2048408119da1d108ab30ca10; auth=eb15704167989bcd9999189c1606769bfc7d94f9; Hm_lpvt_cdfb35f92929b99ae60e80a03194be56=1635219344; JSESSIONID=87CF9877AA751226DED09FE552C5678B'
}
url='https://www.taosj.com/live/api/live/item/list?liveId=330956677111&insertDate=2021-10-20&userId=1759494485&keyword='
response=requests.get(url,headers=headers)

dic2={
    'item_name':[],
    'item_brands':[],
    # 'item_cat':[],
    'item_shop':[],
    'item_old_price':[],
    'item_price':[],
    'item_quantity':[],
    'item_amount':[],
    'buy_count':[],
    'item_atmosphere':[],
}
data=response.json()['data']
# print(data)
for lis in data:
    item_name=lis['itemname']
    item_brands=lis['brand']
    item_old_price=lis['itemprice']
    # item_cat=lis['catName']
    item_shop=lis['shop']
    item_price=lis['price']
    item_quantity=lis['amount']
    item_amount=lis['sales']
    item_buy_count=lis['buycount']
    try:
        item_atmosphere=lis['atmosphere']
    except Exception as e:
        item_atmosphere='-'


    dic2['item_name'].append(item_name)
    dic2['item_brands'].append(item_brands)
    # dic2['item_cat'].append(item_cat)
    dic2['item_shop'].append(item_shop)
    dic2['item_old_price'].append(item_old_price)
    dic2['item_price'].append(item_price)
    dic2['item_quantity'].append(item_quantity)
    dic2['item_amount'].append(item_amount)
    dic2['buy_count'].append(item_buy_count)
    dic2['item_atmosphere'].append(item_atmosphere)


for i in dic2.keys():
    print(len(dic2[i]))
df=pd.DataFrame(dic2,columns=dic2.keys())
df.to_excel('test002.xlsx',index=False)