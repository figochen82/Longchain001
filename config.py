from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

# API配置
# 通义千问API配置（已替换为硅基流动）
QWEN_API_KEY = os.getenv("QWEN_API_KEY")
QWEN_MODEL_NAME = os.getenv("QWEN_MODEL_NAME", "qwen-plus")

# 硅基流动API配置
SILICONFLOW_API_KEY = os.getenv("SILICONFLOW_API_KEY")
SILICONFLOW_API_BASE = os.getenv("SILICONFLOW_API_BASE", "https://api.siliconflow.cn/v1")
SILICONFLOW_MODEL_NAME = os.getenv("SILICONFLOW_MODEL_NAME", "deepseek-ai/deepseek-chat")

# 应用配置
DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "t")
CHAIN_TYPE = os.getenv("CHAIN_TYPE", "stuff")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2048"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))