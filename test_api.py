import requests

# 测试数据
url = 'http://192.168.3.212:5000/api/analyze-image'
data = {
    'question': '测试问题',
    'mode': 'text',
    'ai_background': '测试AI背景'
}

# 发送请求
response = requests.post(url, data=data)

# 打印响应
print(f"响应状态码: {response.status_code}")
print(f"响应内容: {response.json()}")