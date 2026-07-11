import requests
import json

url = "https://worktool.asrtts.cn/wework/sendRawMessage?robotId=748761e866c0445b9da42cadc59bf3d9"

payload = json.dumps({
   "socketType": 2,
   "list": [
      {
         "type": 203,
         "titleList": [
            "喜多川。。"
         ],
         "receivedContent": "你好~"
      }
   ]
})
headers = {
   'User-Agent': 'apifox/1.0.0 (https://www.apifox.cn)',
   'Content-Type': 'application/json'
}

response = requests.request("POST", url, headers=headers, data=payload)

print(response.text)