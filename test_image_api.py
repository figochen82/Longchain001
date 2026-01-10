import requests
import base64

# 测试图片模式下的API调用
def test_image_api():
    # 读取测试图片
    with open('test_image.jpg', 'rb') as f:
        image_data = f.read()
    
    # 创建表单数据
    files = {
        'image': ('test_image.jpg', image_data, 'image/jpeg'),
        'question': (None, '请描述这张图片的内容'),
        'mode': (None, 'image'),
        'ai_background': (None, '你是一名图片分析专家')
    }
    
    # 发送请求
    url = 'http://192.168.3.212:5000/api/analyze-image'
    response = requests.post(url, files=files)
    
    # 打印结果
    print(f"响应状态码: {response.status_code}")
    print(f"响应内容: {response.json()}")

if __name__ == '__main__':
    test_image_api()
