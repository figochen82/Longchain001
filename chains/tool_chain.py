from langchain_openai import OpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import HumanMessage
from langchain_core.utils.function_calling import convert_to_openai_function
from models.siliconflow_model import get_siliconflow_model
from tools.math_tool import get_math_tools


def create_tool_agent_chain():
    """
    创建带工具调用功能的智能体链
    
    Returns:
        function: 可以直接调用的智能体函数
    """
    try:
        # 获取模型
        model = get_siliconflow_model()
        
        # 获取工具列表
        tools = get_math_tools()
        
        # 将工具转换为OpenAI函数格式
        functions = [convert_to_openai_function(tool) for tool in tools]
        
        def agent_executor(inputs):
            """
            智能体执行器
            
            Args:
                inputs: 包含用户输入的字典
            
            Returns:
                dict: 包含输出的字典
            """
            try:
                # 获取用户输入
                user_input = inputs["input"]
                
                # 创建提示
                prompt = ChatPromptTemplate.from_messages([
                    ("system", "你是一个可以使用工具的智能助手。当用户需要进行数学计算时，使用math_calculator、square_root或factorial工具来获取精确结果。"),
                    ("user", user_input),
                ])
                
                # 格式化提示
                formatted_prompt = prompt.format_prompt()
                
                # 调用模型
                response = model.invoke(
                    formatted_prompt.to_messages(),
                    functions=functions
                )
                
                # 检查是否有工具调用
                if hasattr(response, "additional_kwargs") and "function_call" in response.additional_kwargs:
                    function_call = response.additional_kwargs["function_call"]
                    function_name = function_call["name"]
                    function_args = function_call["arguments"]
                    
                    # 查找对应的工具
                    for tool in tools:
                        if tool.name == function_name:
                            # 调用工具
                            tool_result = tool.invoke(eval(function_args))
                            return {"output": f"工具调用结果：{tool_result}"}
                
                # 如果没有工具调用，直接返回模型响应
                return {"output": response.content}
                
            except Exception as e:
                return {"output": f"错误：{str(e)}"}
        
        return agent_executor
    except Exception as e:
        print(f"创建工具调用智能体失败: {e}")
        raise


# 测试代码
if __name__ == "__main__":
    try:
        # 创建工具调用智能体
        agent_executor = create_tool_agent_chain()
        
        # 测试数学计算
        print("测试1: 计算数学表达式")
        result = agent_executor({
            "input": "计算 (2 + 3) * 4 - 5"
        })
        print(f"结果: {result['output']}")
        print()
        
        # 测试平方根
        print("测试2: 计算平方根")
        result = agent_executor({
            "input": "计算 169 的平方根"
        })
        print(f"结果: {result['output']}")
        print()
        
        # 测试阶乘
        print("测试3: 计算阶乘")
        result = agent_executor({
            "input": "计算 6 的阶乘"
        })
        print(f"结果: {result['output']}")
        print()
        
        # 测试复杂计算
        print("测试4: 计算复杂表达式")
        result = agent_executor({
            "input": "计算 2^3 + 4 * 5 - 10 / 2"
        })
        print(f"结果: {result['output']}")
        print()
        
        print("所有测试完成！")
        
    except Exception as e:
        print(f"测试失败: {e}")