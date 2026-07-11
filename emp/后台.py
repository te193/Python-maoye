import requests
import pandas as pa

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.159 Safari/537.36',
    'Cookie': '_ga=GA1.2.1792338263.1635758320; _gid=GA1.2.971413426.1641277122; lang=zhCN; token=$2y$10$dFiAI4STgwD.CeYSXv82ce5ZtVxw.sdqktEqe6MTLDw.Ns5uWLMuu; isLogin=true; maomei_session=eyJpdiI6Ijlpb0tYREtMc3JydVVmZVBZcG1FRHc9PSIsInZhbHVlIjoiTGhTcXhTbDFOa3ozUWhNdDJNVFZ6UlUwQ2Y3NjcwYUl1YTZqRTkxKzZIRUx2WjJMaTNwakdUcDN3OTBjZVF2VSIsIm1hYyI6IjVlNmI0OGE2YTIwODc5Yjg5NDQ0NzhlNzhiNjg2M2E2MGY0MzJiMWM0OTBiYjQ4ZmJmMmIwYmE4YTg0OTk4NDgifQ%3D%3D'
}
url='https://makeup.maoye.cn/admin/user/index?page=1&size=10000&keyword=&shop_piont_name=&supplier_name=&warehouse_name=&shop_id=&shoppe_number=&brand_cname=&status=&role_id=47'

response=requests.get(url,headers=headers)
print(response.text)