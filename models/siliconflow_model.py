from langchain_openai import ChatOpenAI
from config import SILICONFLOW_API_KEY, SILICONFLOW_API_BASE, SILICONFLOW_MODEL_NAME, MAX_TOKENS, TEMPERATURE
import os

def get_siliconflow_model():
    """
    获取硅基流动模型实例
    
    Returns:
        ChatOpenAI: 硅基流动模型实例
    """
    try:
        # 确保API密钥存在
        api_key = SILICONFLOW_API_KEY or os.getenv("OPENAI_API_KEY") or os.getenv("SILICONFLOW_API_KEY")
        if not api_key:
            raise ValueError("API密钥未配置，请设置SILICONFLOW_API_KEY或OPENAI_API_KEY环境变量")
        
        # 使用ChatOpenAI类调用硅基流动API以支持工具调用
        model = ChatOpenAI(
            api_key=api_key,
            base_url=SILICONFLOW_API_BASE,
            model_name=SILICONFLOW_MODEL_NAME,
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE
        )
        return model
    except Exception as e:
        raise Exception(f"获取硅基流动模型实例失败: {e}")

# 测试代码
if __name__ == "__main__":
    try:
        # 测试获取模型实例
        model = get_siliconflow_model()
        print("成功获取硅基流动模型实例")
        
        # 测试模型调用
        response = model.invoke("你好，我是硅基流动AI助手")
        print(f"模型响应: {response.content}")
    except Exception as e:
        print(f"测试失败: {e}")