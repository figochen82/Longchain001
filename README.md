# 智能体工具开发：使用LangChain调用通义千问

## 项目简介
本项目展示了如何使用LangChain框架调用通义千问大模型，实现智能问答、技术支持、创意写作、多轮对话和**自定义工具调用**等功能。特别实现了数学计算相关工具，支持大模型根据用户请求自动选择并调用合适的工具完成任务。

## 技术栈
- Python 3.9+
- LangChain 1.2.0
- 通义千问API / 硅基流动API
- python-dotenv
- pydantic
- requests

## 项目结构
```
Longchain001/
├── main.py              # 主程序入口，演示各种功能
├── config.py            # 配置文件，管理API密钥和参数
├── models/              # 模型相关代码
│   ├── qwen_model.py    # 通义千问模型封装
│   └── siliconflow_model.py  # 硅基流动模型封装（支持工具调用）
├── prompts/             # 提示词模板
│   └── templates.py     # 提示词模板定义
├── chains/              # 调用链定义
│   ├── qwen_chain.py    # 通义千问调用链（基础功能）
│   └── tool_chain.py    # 工具调用智能体链（自定义工具功能）
├── tools/               # 自定义工具实现
│   └── math_tool.py     # 数学计算工具（计算器、平方根、阶乘）
├── utils/               # 工具函数
│   └── helpers.py       # 辅助函数（数学计算、计时、错误处理等）
├── test_tool_usage.py   # 工具调用测试脚本
├── test_siliconflow.py  # 硅基流动模型测试脚本
├── requirements.txt     # 依赖包列表
├── .env                 # 环境变量配置（API密钥等）
├── 开发计划.md          # 开发计划文档
└── README.md            # 项目说明文档
```

## 快速开始

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置API密钥
创建一个`.env`文件，添加API密钥和相关配置：
```
# 通义千问API配置
QWEN_API_KEY=your_qwen_api_key_here
QWEN_API_BASE=https://dashscope.aliyuncs.com/compatible-mode/v1
QWEN_MODEL_NAME=qwen-turbo

# 硅基流动API配置（用于工具调用）
SILICONFLOW_API_KEY=your_siliconflow_api_key_here
SILICONFLOW_API_BASE=https://api.siliconflow.cn/v1
SILICONFLOW_MODEL_NAME=Qwen/Qwen2-72B-Instruct
```

### 3. 运行演示
```bash
python main.py
```

### 4. 单独测试工具调用功能
```bash
python test_tool_usage.py
```

## 功能说明

### 1. 基础问答
使用通义千问回答各种问题，支持自定义提示词模板。

### 2. 技术支持
模拟技术支持场景，分析问题并提供解决方案。

### 3. 创意写作
根据指定主题、风格和长度生成文章。

### 4. 多轮对话
支持多轮对话，具有上下文记忆功能。

### 5. 自定义工具调用
大模型可以根据用户请求自动选择并调用合适的工具完成任务，目前实现了数学计算相关工具：
- **基本数学计算**：支持加减乘除、幂运算、括号等
- **平方根计算**：快速计算平方根
- **阶乘计算**：计算指定数的阶乘

## 模块说明

### 1. main.py
- 项目的主入口文件
- 包含多个演示函数：基础问答、技术支持、创意写作、多轮对话、工具调用
- 演示所有功能的使用方法和效果

### 2. config.py
- 管理项目的配置参数
- 从环境变量加载API密钥
- 配置模型参数（最大令牌数、温度等）

### 3. models/ 目录
- **qwen_model.py**：封装通义千问模型的实例化过程，用于基础功能
- **siliconflow_model.py**：封装硅基流动模型的实例化过程，支持工具调用功能

### 4. prompts/templates.py
- 定义各种场景的提示词模板
- 支持动态参数替换
- 为不同功能提供结构化的提示词

### 5. chains/ 目录
- **qwen_chain.py**：定义基础调用链、对话调用链等功能
- **tool_chain.py**：实现工具调用智能体，将大模型与工具绑定

### 6. tools/ 目录
- **math_tool.py**：实现数学计算相关工具
- 使用@tool装饰器将普通函数转换为LangChain Tool对象
- 支持安全的数学表达式计算

### 7. utils/ 目录
- **helpers.py**：提供各种辅助函数
- 包含安全的数学表达式计算函数
- 提供错误处理和日志记录功能

### 8. 测试脚本
- **test_tool_usage.py**：测试工具调用功能的各种场景
- **test_siliconflow.py**：测试硅基流动模型的基本功能

## 运行调用流程

### 基础功能调用流程
1. 加载配置文件和环境变量
2. 实例化大模型（通义千问）
3. 根据功能选择对应的提示词模板
4. 创建调用链
5. 输入用户请求
6. 获取模型响应

### 工具调用功能流程
1. 加载配置文件和环境变量
2. 实例化支持工具调用的大模型（硅基流动）
3. 加载自定义工具（数学计算工具）
4. 创建工具调用智能体
5. 输入用户请求（通常是需要计算的问题）
6. 智能体分析请求并选择合适的工具
7. 调用工具执行实际计算
8. 将工具返回的结果整理后返回给用户

## 扩展建议

1. 添加更多大模型支持（如GPT、Claude等）
2. 实现RAG（检索增强生成）功能
3. 开发Web界面或API服务
4. 添加更多提示词模板和调用链
5. 扩展工具集（如天气查询、文件操作、网络请求等）
6. 实现更复杂的智能体决策逻辑

## 注意事项

1. 确保API密钥的安全性，不要将其硬编码到代码中
2. 注意API调用次数限制和费用
3. 适当调整模型参数以获得更好的效果
4. 处理好异常情况，确保程序稳定性
5. 工具调用功能需要使用支持工具调用的模型

## 许可证

本项目采用MIT许可证。


