import requests
import pandas as pd

headers={
    'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/95.0.4638.54 Safari/537.36',
    'cookie': 'sso-device=349ac58f501f4095a355e1ea4771f62f; Hm_lvt_b895f975e8e27ad3d07c17b100654055=1655094631; Hm_lpvt_b895f975e8e27ad3d07c17b100654055=1655094631; _ga=GA1.2.1681843109.1655094631; _gid=GA1.2.1500083546.1655094631; _gat_gtag_UA_133692412_1=1',
    'origin': 'https://sj.duanyuer.com',
    'dcm-token': 'eyJ0eXAiOiJKc29uV2ViVG9rZW4iLCJhbGciOiJIUzI1NiJ9.eyJqdGkiOiJoTjU5NXExNjU1MDkwNTExOTU1IiwidW5pb25JZCI6Im9rejI3MDBjX01Ubi1WcEdwUjhXYkoyNmdlRmMiLCJkY21JZCI6OTIyNDAsIm9wZXJhdG9yVHlwZSI6MCwib3BlcmF0b3IiOiLnn63psbzlhL_mlbDmja7nlKjmiLdfbnVsbCJ9.IBtFmi2FOcs_qtTFu5htz4XKnUz6jt8JVT4HBmd_uKE',
    # 'sec-ch-ua':' " Not A;Brand";v="99", "Chromium";v="102", "Google Chrome";v="102"'
}

url='https://sjapi.duanyuer.com/author/product.list'
response=requests.post(url,headers=headers)
print(response.json())