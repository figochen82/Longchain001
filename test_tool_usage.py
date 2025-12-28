#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试工具调用功能
"""

from chains.tool_chain import create_tool_agent_chain


def test_tool_calling():
    """
    测试工具调用功能
    """
    try:
        print("=" * 60)
        print("开始测试工具调用功能")
        print("=" * 60)
        
        # 创建工具调用智能体
        agent_executor = create_tool_agent_chain()
        
        # 测试案例列表
        test_cases = [
            {
                "name": "基本数学计算",
                "input": "计算 2 + 3 * 4"
            },
            {
                "name": "带括号的计算",
                "input": "计算 (2 + 3) * 4 - 5"
            },
            {
                "name": "平方根计算",
                "input": "计算 144 的平方根"
            },
            {
                "name": "阶乘计算",
                "input": "计算 5 的阶乘"
            },
            {
                "name": "幂运算",
                "input": "计算 2 的 10 次方"
            },
            {
                "name": "复杂表达式",
                "input": "计算 2^3 + 4 * 5 - 10 / 2 + sqrt(16)"
            }
        ]
        
        # 执行所有测试案例
        for test_case in test_cases:
            print(f"\n测试: {test_case['name']}")
            print(f"输入: {test_case['input']}")
            print("-" * 40)
            
            try:
                # 调用智能体（直接调用函数，不再使用invoke方法）
                result = agent_executor({
                    "input": test_case['input']
                })
                
                print(f"输出: {result['output']}")
                print(f"状态: 成功")
            except Exception as e:
                print(f"错误: {e}")
                print(f"状态: 失败")
            
            print("-" * 40)
        
        print("\n" + "=" * 60)
        print("所有测试完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"测试失败: {e}")


if __name__ == "__main__":
    test_tool_calling()