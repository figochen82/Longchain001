"""
测试硅基流动模型
"""
import os

# 设置环境变量（如果.env文件不存在）
os.environ.setdefault("SILICONFLOW_API_KEY", "sk-iytrocmfoqubavqlpqolxnefnjcfnpxojoceixzaarigahrz")
os.environ.setdefault("OPENAI_API_KEY", "sk-iytrocmfoqubavqlpqolxnefnjcfnpxojoceixzaarigahrz")  # 同时设置OPENAI_API_KEY
os.environ.setdefault("SILICONFLOW_API_BASE", "https://api.siliconflow.cn/v1")
os.environ.setdefault("SILICONFLOW_MODEL_NAME", "Pro/deepseek-ai/DeepSeek-V3.2")

# 在设置环境变量后再导入模型
from models.siliconflow_model import get_siliconflow_model

def test_siliconflow_model():
    """
    测试硅基流动模型是否能正常响应
    """
    print("测试硅基流动模型...")
    try:
        model = get_siliconflow_model()
        print("模型实例化成功")
        
        # 发送简单的测试请求
        response = model.invoke("你好，这是一个测试请求")
        print(f"模型响应成功: {response[:100]}...")
        
        print("测试通过！")
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        return False

if __name__ == "__main__":
    test_siliconflow_model()