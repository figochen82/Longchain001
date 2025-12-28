from chains.qwen_chain import create_basic_chain, create_conversation_chain
from chains.tool_chain import create_tool_agent_chain


def demo_basic_qa():
    """
    演示基础问答功能
    """
    print("=== 基础问答演示 ===")
    try:
        chain = create_basic_chain("basic_qa")
        result = chain.invoke({"question": "什么是人工智能？"})
        print(f"Q: 什么是人工智能？")
        print(f"A: {result}")
        print()
    except Exception as e:
        print(f"演示失败: {e}")
        print()


def demo_tech_support():
    """
    演示技术支持功能
    """
    print("=== 技术支持演示 ===")
    try:
        chain = create_basic_chain("tech_support")
        result = chain.invoke({"question": "如何解决Python中的ImportError？"})
        print(f"Q: 如何解决Python中的ImportError？")
        print(f"A: {result}")
        print()
    except Exception as e:
        print(f"演示失败: {e}")
        print()


def demo_conversation():
    """
    演示对话功能
    """
    print("=== 对话功能演示 ===")
    try:
        chain, memory = create_conversation_chain()
        
        # 第一次对话
        input1 = "你好，我想了解一红军长征的历史"
        result1 = chain.invoke({"chat_history": memory.load_memory_variables({})["chat_history"], "input": input1})
        print(f"用户: {input1}")
        print(f"AI: {result1}")
        
        # 更新对话历史
        memory.save_context({"input": input1}, {"output": result1})
        
        # 第二次对话
        input2 = "它对后来的解放有什么影响？"
        result2 = chain.invoke({"chat_history": memory.load_memory_variables({})["chat_history"], "input": input2})
        print(f"用户: {input2}")
        print(f"AI: {result2}")
        print()
    except Exception as e:
        print(f"演示失败: {e}")
        print()


def demo_creative_writing():
    """
    演示创意写作功能
    """
    print("=== 创意写作演示 ===")
    try:
        chain = create_basic_chain("writing")
        result = chain.invoke({"topic": "未来城市", "style": "科幻", "length": "500"})
        print(f"主题: 未来城市")
        print(f"风格: 科幻")
        print(f"字数要求: 500字左右")
        print(f"文章内容: {result}")
        print()
    except Exception as e:
        print(f"演示失败: {e}")
        print()


def demo_tool_calling():
    """
    演示工具调用功能
    """
    print("=== 工具调用演示 ===")
    try:
        # 创建工具调用智能体
        agent_executor = create_tool_agent_chain()
        
        # 测试数学计算工具
        test_cases = [
            {"name": "阶乘计算", "input": "计算 6 的阶乘"},
            {"name": "平方根计算", "input": "计算 169 的平方根"},
            {"name": "复杂表达式", "input": "计算 2^3 + 4 * 5 - 10 / 2"}
        ]
        
        for test_case in test_cases:
            print(f"\n测试: {test_case['name']}")
            print(f"用户: {test_case['input']}")
            
            # 调用智能体
            result = agent_executor({"input": test_case['input']})
            
            print(f"AI: {result['output']}")
            
        print()
        print("=== 工具调用演示完成 ===")
    except Exception as e:
        print(f"演示失败: {e}")
        print()


if __name__ == "__main__":
    # 运行所有演示
    demo_basic_qa()
    demo_tech_support()
    demo_conversation()
    demo_creative_writing()
    demo_tool_calling()
    
    print("所有演示结束！")