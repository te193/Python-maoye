from Sql.qfsql import qfsql
from dingtalkchatbot.chatbot import DingtalkChatbot

qf=qfsql()

## 商品预警群蜡笔小新
# webhook = 'https://oapi.dingtalk.com/robot/send?access_token=ccca14b8a68f8a55494d7f150c5381cd65f77204bb7f34187b2654be8f25991d'
# secret = 'SECf1ce35caf1c29a3f15d3903f7546bb5030ace7a05827426eefe4d561d1cbab05'


## 运营大群蜡笔小新
webhook = 'https://oapi.dingtalk.com/robot/send?access_token=d5e0267154c76e2179384006ee6ad9ac88ac8b418f68e75503014a95db32d827'
secret='SEC3caeeb5a14294682c6bf227857d24f49f19a6c5e4214badfbfc835d983f44f89'


# 蜡笔小新
xiaoding = DingtalkChatbot(webhook, secret=secret)  # 方式二：勾选“加签”选项时使用（v1.5以上新功能）

sql='''
with a as (
select# count(distinct mps.sku_no )#
distinct   mcb.brand_cn_name as '品牌',mp.name as '产品名称', mp.spu_no,mps.sku_no, mps.item_no as'货号', mps.sku_info as '规格',sum(mpis.stock) as'库存'
,ww.name as '门店名称',ww.org_code as '门店号'
from mz_product mp 
inner join mz_product_sku mps ON mps.spu_no = mp.spu_no 
inner join mz_product_item_storage mpis ON mpis.item_no = mps.item_no 
inner join mz_warehouse ww on mpis.warehouse_code=ww.warehouse_code
INNER  join mz_common_brand mcb  on mp.brand_id =mcb.id 
where mpis.stock >= 0
and mp.is_show = 1   ## 上架 
AND mpis.status =1  #启售状态
#and ww.name ='1601重庆江北'
#AND mps.item_no ='0069223638'
AND mp.status=1
AND mp.audit_status=4
GROUP BY mps.item_no,mp.spu_no 
HAVING 库存 =0
order by 门店名称 DESC)
select a.品牌,count(distinct a.spu_no) as '缺货商品数' from a group by a.品牌 order by 缺货商品数 desc
'''

data = qf.data_fetcher_xiaochengxu(sql)
data_sum=data['缺货商品数'].sum()
data_1=data.iloc[:20,:]

s=''
for i in data_1.values:
    s+=f'{i[0]}    {i[1]}\n'

msg=f'''
截止目前缺货商品数总的为【{data_sum}】，
其中缺货商品数前20的品牌情况如下：
-----------------------------
{s}
-----------------------------
更多详情请点击连接查看
[点击查看详情](http://mzreport.maoye.cn/public/question/324fd6ae-4d68-409d-96fe-966d5d3a3f29) \n 
'''
# xiaoding.send_markdown(title='库存为零商品提醒',
#                        text=msg,
#                        is_at_all=False)
print(msg)
