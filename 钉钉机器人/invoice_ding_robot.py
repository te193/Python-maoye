import datetime
from dingtalkchatbot.chatbot import DingtalkChatbot


# webhook = 'https://oapi.dingtalk.com/robot/send?access_token=c636abc1c7f6749445bbbcfbaed3b83b2df5c82f3d0dc23dc99c24bc8108ca18'
# secret='SEC6e74025032fa6a79d20ddbaf7fbf6b0dfd706f7f0e426bbeb5e9303564179c93'

webhook='https://oapi.dingtalk.com/robot/send?access_token=d5e0267154c76e2179384006ee6ad9ac88ac8b418f68e75503014a95db32d827'
secret='SEC3caeeb5a14294682c6bf227857d24f49f19a6c5e4214badfbfc835d983f44f89'


xiaoding = DingtalkChatbot(webhook, secret=secret)  # 方式二：勾选“加签”选项时使用（v1.5以上新功能）

day=datetime.datetime.now().day
x=26-day
# at_mobiles=['15028179652','18978805057']

at_mobiles=['13266860398','13713621738','15334159479','17873707647']

msg=f'''
Duang！提交货单的日{'近'*x}了！\n
又是元气{'满'*x}满的一天！
\n!['图片'](https://hans3355.oss-cn-shenzhen.aliyuncs.com/vd.jpg) 
'''


# xiaoding.send_markdown(title='货单提醒',
#                        text=msg,
#                        at_mobiles=at_mobiles,
#                        is_at_all=False)

print(msg)
