import pandas as pd
import warnings
import threading
import requests
import datetime
from sqlalchemy import create_engine
from Sql.qfsql import qfsql


# 定义时间
dt=datetime.datetime.now().date()
# 当前时间的前一天
date=dt+datetime.timedelta(-1)
# 拼接年月日
if date.month<10:
    if date.day<10:
        date1 = str(date.year) + '0' + str(date.month) + '0'+str(date.day)
    else:
        date1 = str(date.year) + '0' + str(date.month) + str(date.day)
else:
    if date.day < 10:
        date1 = str(date.year) + str(date.month) + '0' + str(date.day)
    else:
        date1 = str(date.year) + str(date.month) + str(date.day)


# 定义数据库连接游标
conn = create_engine('mysql+pymysql://hanswang:J5fj72ImdbfKtjB8nl1BnvWJE8W3Wq@rm-bp1v5ihz793i9h1391o.mysql.rds.aliyuncs.com:3306/mlh_data?charset=utf8')
qf2 = qfsql()
warnings.filterwarnings('ignore')

print(date1)
# 爬虫获取商品访问数据
headers={
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.159 Safari/537.36',
    'cookie':'_ga=GA1.2.1842865736.1631779417; _gcl_au=1.1.2004190671.1631779418; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%223bff6bbe8920f19f5cde0dd067bf6f95%40devS%22%2C%22first_id%22%3A%22%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E8%87%AA%E7%84%B6%E6%90%9C%E7%B4%A2%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC%22%2C%22%24latest_referrer%22%3A%22https%3A%2F%2Fwww.baidu.com%2Flink%22%2C%22%24latest_utm_medium%22%3A%22cpd%22%7D%2C%22%24device_id%22%3A%2217beda1eaf8bc8-0ee4fcc46ff007-c343365-2073600-17beda1eaf9c5d%22%7D; JSESSIONID=FJLBy8AXAlRQmOASwBP2_qvD9cXApk41zyzg6XDd; pc-bi-server=51160f5c-d803-4ac3-84a0-628715559170; pc-bi-server.sig=8mJDX1NYz-r9KdPRFJw70BT9ta4'

}
url1=f'https://youshu.tencent.com/dc/api/api/products/export?beginTime={date1}&endTime={date1}&from=1&size=2000000&skuCatName=&orderByColumn=payAmt&orderByType=desc'
respons=requests.get(url1,headers=headers,verify=False)
con=respons.content
# 本地化数据
with open(f'./data/商品明细表/商品明细{date}.xlsx','wb') as f:
    f.write(con)