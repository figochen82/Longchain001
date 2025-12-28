from langchain_core.tools import tool
from utils.helpers import calculate_math_expression


@tool

def math_calculator(expression: str) -> str:
    """
    数学计算工具，用于计算数学表达式
    
    Args:
        expression: 数学表达式字符串，支持基本的加减乘除、幂运算和括号
        例如："2 + 3 * 4"，"(2 + 3) * 4"，"2 ^ 3 + 4"
    
    Returns:
        str: 计算结果
    """
    return calculate_math_expression(expression)


@tool

def square_root(number: float) -> str:
    """
    计算平方根工具
    
    Args:
        number: 要计算平方根的数字
    
    Returns:
        str: 平方根计算结果
    """
    import math
    try:
        if number < 0:
            return "错误：不能计算负数的平方根"
        result = math.sqrt(number)
        return f"平方根计算结果: {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"


@tool

def factorial(number: int) -> str:
    """
    计算阶乘工具
    
    Args:
        number: 要计算阶乘的非负整数
    
    Returns:
        str: 阶乘计算结果
    """
    import math
    try:
        if number < 0:
            return "错误：不能计算负数的阶乘"
        if not isinstance(number, int):
            return "错误：只能计算整数的阶乘"
        result = math.factorial(number)
        return f"阶乘计算结果: {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"


# 获取所有工具的列表
def get_math_tools():
    """
    获取所有数学工具的列表
    
    Returns:
        list: 数学工具列表
    """
    return [math_calculator, square_root, factorial]


# 测试代码
if __name__ == "__main__":
    try:
        # 测试数学计算器
        result = math_calculator.invoke("2 + 3 * 4")
        print(f"数学计算测试结果: {result}")
        
        # 测试平方根计算
        result = square_root.invoke(16)
        print(f"平方根测试结果: {result}")
        
        # 测试阶乘计算
        result = factorial.invoke(5)
        print(f"阶乘测试结果: {result}")
        
        # 获取所有工具
        tools = get_math_tools()
        print(f"所有数学工具: {[tool.name for tool in tools]}")
    except Exception as e:
        print(f"测试失败: {e}")