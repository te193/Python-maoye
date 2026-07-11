import random
import requests
import re
import pandas as pd
import time
import warnings
# from fake_useragent import UserAgent
warnings.filterwarnings('ignore')


# 获取各直播间id
def get_room_id(token,headers,random_set,rooms,cookie):
    # 直播间网页链接
    # url=f'https://live.weixin.qq.com/livemp/cgi/broadcast/getrooms?token={token}&lang=zh_CN&cur=1&per=10&keyword=&random={random_set}'
    # response=requests.get(url,headers=headers)
    # rooms=response.json()['rooms']
    df1=pd.DataFrame()
    for i in rooms:
        print(i)
        dic1=get_interactive_data(i,token,random_set,headers,cookie)
        df2=pd.DataFrame(dic1,index=[i])
        df1=df1.append(df2)
        # name=i['name']
        # break
    df1=df1[['房间号','直播间名称','直播时间','直播时长','峰值在线人数','观看人数','观看次数',
             '平均时长','单次订阅人数','分享次数','评论次数','点赞次数','商品数量','商品点击人数','商品点击次数']]
    df1.to_csv('../data/直播互动数据汇总.csv',index=False)
# print(token)


def get_interactive_data(room_id,token,random_set,headers,cookie,dic1={}):
    dic1['房间号']=room_id
    # dic1['直播间名称']=room_name

    # 获取直播开始与结束时间
    live_start_end_time=f'https://live.weixin.qq.com/livemp/cgi/broadcast/getroomByid?roomId={room_id}&token={token}&lang=zh_CN&random={random_set}'
    response_0 = requests.get(live_start_end_time, headers=headers)
    json_0 = response_0.json()
    dic1['直播间名称']=json_0['name']
    start_time=time.strftime("%Y/%m/%d %H:%M",time.localtime(json_0['startTime']))
    end_time=time.strftime("%H:%M",time.localtime(json_0['endTime']))
    dic1['直播时间']=start_time+'-'+end_time
    time.sleep(1)
    # 获取直播时长和长期订阅人数
    live_broadcast_duration_url=f'https://live.weixin.qq.com/livemp/cgi/broadcast/getControlData?roomId={room_id}&needRankInfo=true&token={token}&lang=zh_CN&random={random_set}'
    response_1=requests.get(live_broadcast_duration_url,headers=headers)
    json_1=response_1.json()
    # print(json_1)
    # 获取直播时长
    try:
        a=lambda x: str(x) if int(x)>=10 else f'0{str(x)}'
        hour=a(json_1['time']['H'])
        minutes=a(json_1['time']['M'])
        seconds=a(json_1['time']['S'])
        dic1['直播时长']=f"{hour}:{minutes}:{seconds}"
    except:
        dic1['直播时长']='已过期'
    dic1['累计长期订阅人数']=json_1['followerNum']
    time.sleep(1)

    # 获取商品连接数据
    goods_quantity_url=f'https://live.weixin.qq.com/livemp/cgi/broadcast/getgoods?roomId={room_id}&token={token}&lang=zh_CN&random={random_set}'
    response_3 = requests.get(goods_quantity_url, headers=headers)
    json_3 = response_3.json()
    # print(json_3)
    goods=json_3['goods']
    num=0
    for i in goods:
        if re.search(r'.*?二维码.*?',i['name']) or re.search(r'.*?输入.*?口令，抢.*?券！.*?',i['name']) or re.search(r'.*?粉丝.*?群.*?',i['name']) or i['onShelves']==0:
            continue
        else:
            num+=1
    dic1['商品数量']=num
    time.sleep(2)

    # 获取各种观看数据
    try:
        dic2=get_watch_data(room_id,token,cookie,dic1)
        return dic2
    except:
        for i in range(5):
            print(f'第{i+1}次访问')
            try:
                dic2 = get_watch_data(room_id, token, cookie, dic1)
                return dic2
            except:
                time.sleep(5)
                continue


def get_watch_data(room_id,token,cookie,dic1):
    random_set = random.random()
    headers = {
        # 'User-Agent': UserAgent().random,
        'User-Agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Mobile Safari/537.36',
        'cookie': cookie
    }
    live_viewing_data_url = f'https://live.weixin.qq.com/livemp/cgi/broadcast/getstat?roomId={room_id}&token={token}&lang=zh_CN&random={random_set}'
    response_2 = requests.get(live_viewing_data_url, headers=headers)
    json_2 = response_2.json()
    watch_data = json_2['watchData']
    dic1['观看人数'] = watch_data['watchUv']
    dic1['观看次数'] = watch_data['watchPv']
    dic1['峰值在线人数'] = watch_data['maxOnlineUv']
    m, s = divmod(int(watch_data['averageWatchTime']), 60)
    h, m = divmod(m, 60)
    dic1['平均时长'] = "%02d:%02d:%02d" % (h, m, s)
    # 获取点赞互动数据
    interactive_data = json_2['interactionData']
    dic1['分享人数'] = interactive_data['shareUv']
    dic1['分享次数'] = interactive_data['sharePv']
    dic1['点赞人数'] = interactive_data['likeUv']
    dic1['点赞次数'] = interactive_data['likePv']
    dic1['评论人数'] = interactive_data['commentUv']
    dic1['评论次数'] = interactive_data['commentPv']
    # 获取商品推送数据
    goods_data = json_2['goodsData']
    dic1['累计推送次数'] = goods_data['pushCnt']
    dic1['商品点击人数'] = goods_data['clickUv']
    dic1['商品点击次数'] = goods_data['clickPv']
    # 获取订阅数据
    subscribers_data = json_2['subscribeData']
    dic1['单次订阅人数'] = subscribers_data['subscribeUv']
    dic1['单次订阅次数'] = subscribers_data['subscribePv']
    return dic1


if __name__ == '__main__':
    # 获取cookie和token
    cookie = \
        'pgv_pvid=9279418065; RK=jTFltQ5xQC; ptcz=acda019d7d9afc2f6bff771888888f3c08ca9cf2d388b35f53041aff91c1dd81; wxuin=68564891888179; ua_id=5zIcT5EcK9H6vIhVAAAAAIgBPy395jETUp9i6RiJddE=; openid=oHm4E5gR6buC1EXdqtEPPGvpk1f4; data_bizuin=3859050014; slave_user=gh_0da764b0d154; version=1; uuid=b798fcdf7878f4ca2b18c2e1337f251a; slave_sid=WUpTTU5QX3NWcXYxajU0Yl9XY3pMaDZqWVFMazlfY28zVUJ4R2lpZjhoX3VUcm5yYzFTOFpxbVFURXlmQlBuRTh1eWczSVhOUWJyaFdQb3JubjJpdFM2OGxFcDB4Z2R1aHlZSWhVTGVXajFtVUlBOUxJalBybzFpSjNrRkhIcmJMQmQ0dGxqa1pUSlJhV09o; token=468418165; rand_info=CAESIFdmYJo5iZboMZJ4Y5oQigMOEFAoac5pb7BPmpOmjkvY'
    token = re.findall(r'.*?token=(.*?);.*?', cookie)[0]
    headers = {
        'User-Agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/107.0.0.0 Mobile Safari/537.36',
        # 'User-Agent': UserAgent().random,
        'cookie': cookie
    }
    # 各直播的房间号
    rooms=["2779","2783"]
    random_set = random.random()
    get_room_id(token,headers,random_set,rooms,cookie)

    print('done!!')
    print()