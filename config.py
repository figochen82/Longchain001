from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

# API配置
# 通义千问API配置（已替换为硅基流动）
QWEN_API_KEY = os.getenv("QWEN_API_KEY")
QWEN_MODEL_NAME = os.getenv("QWEN_MODEL_NAME", "qwen-plus")

# 硅基流动API配置
SILICONFLOW_API_KEY = "sk-iytrocmfoqubavqlpqolxnefnjcfnpxojoceixzaarigahrz"
SILICONFLOW_API_BASE = os.getenv("SILICONFLOW_API_BASE", "https://api.siliconflow.cn/v1")
SILICONFLOW_MODEL_NAME = "Pro/deepseek-ai/DeepSeek-V3.2"
# 应用配置
DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "t")
CHAIN_TYPE = os.getenv("CHAIN_TYPE", "stuff")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "2048"))
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))

# 火山引擎API配置
ARK_API_KEY = os.getenv("ARK_API_KEY", "")
ARK_API_BASE = "https://ark.cn-beijing.volces.com/api/v3/bots"
ARK_MODEL_NAME = "bot-20260111132142-w2wvq"  # 火山引擎-文生文
ARK_MODEL_NAME_VISION = "bot-20260111140626-vs867"  # 火山引擎-图生文

# dify API配置
DIFY_API_KEY = "app-CPtqghnkZJeLpqT8KudYoxB6"
DIFY_API_BASE = "http://cnshasds1000.sha.cn.corp/v1"
DIFY_CHAT_ENDPOINT = "/chat-messages"