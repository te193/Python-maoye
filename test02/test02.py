import requests
import pandas as pd


headers={
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.159 Safari/537.36',
    'cookie':'_ga=GA1.2.1842865736.1631779417; _gcl_au=1.1.2004190671.1631779418; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%223bff6bbe8920f19f5cde0dd067bf6f95%40devS%22%2C%22first_id%22%3A%22%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E8%87%AA%E7%84%B6%E6%90%9C%E7%B4%A2%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC%22%2C%22%24latest_referrer%22%3A%22https%3A%2F%2Fwww.baidu.com%2Flink%22%2C%22%24latest_utm_medium%22%3A%22cpd%22%7D%2C%22%24device_id%22%3A%2217beda1eaf8bc8-0ee4fcc46ff007-c343365-2073600-17beda1eaf9c5d%22%7D; pc-bi-server=51160f5c-d803-4ac3-84a0-628715559170; pc-bi-server.sig=8mJDX1NYz-r9KdPRFJw70BT9ta4'
}
url='https://lingshou.tencent.com/dc/api/api/products/list?beginTime=20211001&endTime=20211008&from=1&size=100000&skuCatName=&orderByColumn=tdbankImpDate&orderByType=desc&requestId=fde5a4d4-8600-4db6-88e5-6235b294d086'


respons=requests.get(url,headers=headers)
con=respons.json()
list1=con['data']['datas']
