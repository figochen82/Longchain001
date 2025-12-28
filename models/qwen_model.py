from langchain_openai import OpenAI
from config import SILICONFLOW_API_KEY, SILICONFLOW_API_BASE, SILICONFLOW_MODEL_NAME, MAX_TOKENS, TEMPERATURE

def get_siliconflow_model():
    """
    实例化硅基流动模型
    
    Returns:
        OpenAI: 硅基流动模型实例
    """
    try:
        model = OpenAI(
            api_key=SILICONFLOW_API_KEY,
            base_url=SILICONFLOW_API_BASE,
            model=SILICONFLOW_MODEL_NAME,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS
        )
        return model
    except Exception as e:
        raise Exception(f"实例化硅基流动模型失败: {e}")

# 保持向后兼容
def get_qwen_model():
    """
    向后兼容的函数，调用硅基流动模型
    
    Returns:
        OpenAI: 硅基流动模型实例
    """
    return get_siliconflow_model()

# 测试代码
if __name__ == "__main__":
    try:
        model = get_siliconflow_model()
        response = model("你好，我是AI助手")
        print(f"模型响应: {response}")
    except Exception as e:
        print(f"测试失败: {e}")